from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from data import Order, Claim
from trust_store import TrustStore

class Engine:
    def __init__(self, trust_store: TrustStore):
        self.trust_store = trust_store
    
    def claim_weight(self, claim: Claim) -> float:
        learned_adj = self.trust_store.learned_adjustment(claim.source)
        
        # Recency factor: newer claims get a boost (exponential decay over 30 days)
        days_old = (datetime.now() - claim.timestamp).days
        recency_factor = max(0.5, 1.0 - (days_old / 60.0))  # Decays to 0.5 over 60 days
        
        # Verified bonus
        verified_bonus = 1.2 if claim.verified else 1.0
        
        weight = (claim.base_authority + learned_adj) * recency_factor * verified_bonus
        return max(0.0, min(1.0, weight))
    
    def detect_conflicts(self, order: Order) -> List[Dict]:
        conflicts = []
        
        # Group claims by field
        field_claims: Dict[str, List[Claim]] = {}
        for claim in order.claims:
            if claim.field not in field_claims:
                field_claims[claim.field] = []
            field_claims[claim.field].append(claim)
        
        # Check each field for conflicts
        for field, claims in field_claims.items():
            distinct_values = set(str(c.value) for c in claims)
            
            if len(distinct_values) > 1:
                # Conflict detected
                evidence = []
                total_weight = 0.0
                
                for claim in claims:
                    weight = self.claim_weight(claim)
                    total_weight += weight
                    evidence.append({
                        "source": claim.source,
                        "value": claim.value,
                        "weight": weight,
                        "timestamp": claim.timestamp,
                        "base_authority": claim.base_authority,
                        "verified": claim.verified
                    })
                
                # Find weighted winner
                if total_weight > 0:
                    winner = max(evidence, key=lambda x: x["weight"])
                    confidence = winner["weight"] / total_weight
                else:
                    winner = evidence[0]
                    confidence = 0.5
                
                # Generate verdict
                verdict = self._generate_verdict(field, evidence, winner, confidence)
                
                conflicts.append({
                    "field": field,
                    "evidence": evidence,
                    "winner": winner,
                    "confidence": confidence,
                    "verdict": verdict
                })
        
        return conflicts
    
    def _generate_verdict(self, field: str, evidence: List[Dict], winner: Dict, confidence: float) -> str:
        sources_by_value = {}
        for e in evidence:
            val_str = str(e["value"])
            if val_str not in sources_by_value:
                sources_by_value[val_str] = []
            sources_by_value[val_str].append(e["source"])
        
        top_value = str(winner["value"])
        top_sources = ", ".join(sources_by_value[top_value])
        
        if confidence >= 0.7:
            return f"Strong consensus: {top_sources} agree on {top_value} for {field}"
        elif confidence >= 0.5:
            return f"Moderate confidence: {top_sources} suggest {top_value} for {field}, but verify with other sources"
        else:
            return f"Low confidence: Significant disagreement on {field}. {top_sources} claims {top_value}, but manual review recommended"
    
    def check_fulfillment_risk(self, order: Order) -> Dict:
        # Extract quantity claims
        quantity_claims = [c for c in order.claims if c.field == "quantity"]
        
        if not quantity_claims:
            return {"risk": "unknown", "message": "No quantity data available"}
        
        # Use weighted winner for quantity
        weighted_quantities = [(self.claim_weight(c), c.value) for c in quantity_claims]
        best_claim = max(weighted_quantities, key=lambda x: x[0])
        agreed_quantity = best_claim[1]
        
        # Check against inventory and supplier max
        issues = []
        
        if order.inventory_available is not None and agreed_quantity > order.inventory_available:
            shortfall = agreed_quantity - order.inventory_available
            issues.append(f"Inventory shortfall: {shortfall} units requested but only {order.inventory_available} available")
        
        if order.supplier_max is not None and agreed_quantity > order.supplier_max:
            excess = agreed_quantity - order.supplier_max
            issues.append(f"Supplier capacity exceeded: {excess} units over max of {order.supplier_max}")
        
        if issues:
            return {
                "risk": "critical",
                "message": "; ".join(issues),
                "agreed_quantity": agreed_quantity
            }
        
        return {
            "risk": "none",
            "message": f"Quantity {agreed_quantity} within inventory and supplier limits",
            "agreed_quantity": agreed_quantity
        }
    
    def compute_order_risk(self, conflicts: List[Dict], fulfillment_risk: Dict) -> str:
        if fulfillment_risk["risk"] == "critical":
            return "Critical"
        
        if not conflicts:
            return "Normal"
        
        # Count conflict severity
        high_confidence_conflicts = sum(1 for c in conflicts if c["confidence"] < 0.5)
        medium_confidence_conflicts = sum(1 for c in conflicts if 0.5 <= c["confidence"] < 0.7)
        
        if high_confidence_conflicts >= 2:
            return "High"
        elif high_confidence_conflicts >= 1 or medium_confidence_conflicts >= 2:
            return "Medium"
        elif medium_confidence_conflicts >= 1:
            return "Low"
        else:
            return "Normal"
    
    def operational_health_score(self, all_results: List[Dict]) -> float:
        if not all_results:
            return 100.0
        
        risk_weights = {
            "Critical": 0,
            "High": 25,
            "Medium": 50,
            "Low": 75,
            "Normal": 100
        }
        
        total_score = sum(risk_weights.get(r.get("risk_level", "Normal"), 50) for r in all_results)
        return total_score / len(all_results)
