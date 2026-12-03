from UPRM_EdgeEnvironment import UPRM_EdgeEnvironment
#AST Tree blueprint - defines the building blocks for the AST tree for the parser to use.
class ASTNode: pass

class AST_Op(ASTNode):
    def __init__(self, expr1, op, expr2):
        self.left = expr1
        self.op = op
        self.right = expr2

    def __repr__(self):
            return f"Tree( left - {self.left}, operator - {self.op}, right - {self.right})"
   
class AST_IF_NODE(ASTNode):
    def __init__(self, condition, statement, else_state = None):
        self.condition = condition
        self.statement = statement
        self.else_state = else_state

    def __repr__(self):
        if self.else_state != None:
             return f"IF(condition -{self.condition}, statement block - {self.statement}, else_statement -{self.else_state})" 
        else:
            return f"IF(condition -{self.condition}, statement block - {self.statement})"

    
class AST_UNARY(ASTNode):
    def __init__(self, uminus, Num):
        self.uminus = uminus
        self.num = Num

    def __repr__(self):
            return f"Unary(The minus - {self.uminus}, Number - {self.num})"
    
class AST_LITERALS(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Literal(value- {self.value})"

class AST_VARIABLE(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
            return f"Variable(name - {self.name})"

    
class AST_WHILE(ASTNode):
    def __init__(self, condition, statement):
        self.condition = condition
        self.statement = statement

    def __repr__(self):
            return f"While(condition - {self.condition}, statement - {self.statement})"
    
class AST_FOR(ASTNode):
    def __init__(self, initiate, condition, update, statement):
        self.initiate = initiate
        self.condition = condition
        self.update = update
        self.statement = statement

    def __repr__(self):
            return f"FOR(initiate - {self.initiate}, condition - {self.condition}, update - {self.update}, statement - {self.statement})"

class AST_FUNCTION(ASTNode):
    def __init__(self, name, params, statement):
        self.name = name
        self.params = params
        self.statement = statement
        self.memory = {}

    def __repr__(self):
            return f"Function(name - {self.name}, Parameters - {self.params}, statement - {self.statement})"
    
class AST_RETURN(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Return(value - {self.value})"


class AST_CALL(ASTNode):
    def __init__(self, function_name, args):
        self.name = function_name
        self.args = args

    def __repr__(self):
            return f"Function call(function name - {self.name}, arguments - {self.args})"

class AST_LET(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Let(name of variable - {self.name}, assignment expresion - {self.expr})"



class AST_ASSIGN(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
            return f"Assign(name of variable - {self.name}, Assignment - {self.expr})"


class AST_PRINT(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
            return f"Print( value - {self.value})"

class AST_STATEMENTS(ASTNode):
    def __init__(self, statement1, statement2):
        self.statement1 = statement1
        self.statement2 = statement2

    def __repr__(self):
            return f"Statement block(statement - {self.statement1}, 2 statement - {self.statement2})"


class AST_ARRAY_ASSIGN(ASTNode):
    def __init__(self, name, index, value):
        self.name = name
        self.index = index
        self.value = value

    def __repr__(self):
         return f"Array assign(name - {self.name}, number - {self.index}, expression - {self.value})"


class AST_ARRAY_ACCESS(ASTNode):
    def __init__(self, array, index):
        self.array = array    
        self.index = index    

    def __repr__(self):
        return f"Array access(array - {self.array}, index - {self.index})"

class AST_ARRAY_CONSTRUCTOR(ASTNode):
    def __init__(self, data_type, size):
        self.data_type = data_type
        self.size = size

    def __repr__(self):
        return f"ArrayConstructor(type - {self.data_type}, size - {self.size})"

class AST_ANNOTATION(ASTNode):
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Annotation(name - {self.name}, value - {self.value})"

class AST_FUNCTION_WITH_ANNOTATION(ASTNode):
    def __init__(self, annotation, name, params, statement):
        self.annotation = annotation
        self.name = name
        self.params = params
        self.statement = statement

    def __repr__(self):
        return f"AnnotatedFunction(annotation - {self.annotation}, name - {self.name}, params - {self.params}, body - {self.statement})"
