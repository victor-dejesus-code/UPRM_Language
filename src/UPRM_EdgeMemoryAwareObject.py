class MemoryBudgetError(Exception):
    pass
class UndefinedFunctionError(NameError):
    pass
class WrongArgumentCountError(ValueError):
    pass
class UPRM_EdgeMemoryAwareObject:

    def __init__(self):
        self.memory_used = 0
        self.budget = None

    def setBudget(self, budget):
        budget = budget.strip().lower()
        
        if budget.endswith('kb'):
            self.budget = int(budget[:-2]) * 10**3
        
        elif budget.endswith('mb'):
            self.budget = int(budget[:-2]) * 10**6
        
        elif budget.endswith('b'):
            self.budget = int(budget[:-1])
        
        else:
            raise ValueError("Invalid memory unit")

    def isOnBudget(self, size):
        if self.budget is None:
            return True
        required_memory = 4 * size
        if self.memory_used + required_memory > self.budget:
            return False
        self.memory_used += required_memory
        return True

    def MemoryBudgetError(self):
        raise MemoryBudgetError("exceed memory")