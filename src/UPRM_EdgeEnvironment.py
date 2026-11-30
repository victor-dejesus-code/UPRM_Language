# Lexical Environment
class UPRM_EdgeEnvironment:
    def __init__(self,parent = None):
        self.bindings = {}
        self.parent = parent

    # defining a variable
    def define(self,name,value):
        self.bindings[name] = value

    # searching variable in environment
    def lookup(self, name):
        if name in self.bindings:
            return self.bindings[name]
        if self.parent:
            return self.parent.lookup(name)
        raise NameError (f"Undefined variable {name}")

    # assign operation
    def assign(self, name, value):
        if name in self.bindings:
            self.define(name,value)
        elif self.parent:
            self.parent.assign(name, value)
        else:
            raise NameError(f"Undefined variable {name}")