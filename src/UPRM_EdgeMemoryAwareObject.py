class UPRM_EdgeMemoryAwareObject:
    def __init__(self , budget):
        self.budget = budget
        self.memory_used = 0
    # recives size in bytes    
    def isOnBudget(self,size):
        self.memory_used += 4 * size
        if self.memory_used <= self.budget:
            return True
        return False


