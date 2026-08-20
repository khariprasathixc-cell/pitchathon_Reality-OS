from typing import Dict

class TrustStore:
    def __init__(self):
        self.store: Dict[str, Dict[str, int]] = {}
    
    def _get_source_stats(self, source_name: str) -> Dict[str, int]:
        if source_name not in self.store:
            self.store[source_name] = {"times_correct": 0, "times_incorrect": 0}
        return self.store[source_name]
    
    def learned_adjustment(self, source_name: str) -> float:
        stats = self._get_source_stats(source_name)
        total = stats["times_correct"] + stats["times_incorrect"]
        
        if total == 0:
            return 0.0
        
        accuracy = stats["times_correct"] / total
        # Small adjustment: ±0.1 based on accuracy, clamped
        adjustment = (accuracy - 0.5) * 0.2
        return max(-0.1, min(0.1, adjustment))
    
    def record_outcome(self, source_name: str, was_correct: bool):
        stats = self._get_source_stats(source_name)
        if was_correct:
            stats["times_correct"] += 1
        else:
            stats["times_incorrect"] += 1
    
    def get_effective_authority(self, source_name: str, base_authority: float) -> float:
        adjustment = self.learned_adjustment(source_name)
        effective = base_authority + adjustment
        return max(0.0, min(1.0, effective))
    
    def get_all_sources_stats(self) -> Dict[str, Dict[str, int]]:
        return self.store.copy()
