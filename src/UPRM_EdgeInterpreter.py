# import UPRM_EdgeEnvironment
# import UPRM_EdgeMemoryAwareObject
class UPRM_EdgeInterpreter:
    def __init__(self , ast):
        self.placeholder = None
        self.ast = ast
        