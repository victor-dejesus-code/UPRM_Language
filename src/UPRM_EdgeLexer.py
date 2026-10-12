import ply.lex as lex
from ply.lex import TOKEN

class UPRM_EdgeLexer(object):

    # keywords defined in a dict to handle identifier error
    keywords = {'if' : 'IF','else' : 'ELSE','while' : 'WHILE','func' :'FUNC' ,
    'let' : 'LET','return':'RETURN','true' : 'BOOL','false' : 'BOOL',
    'int' : 'INTEGER','float': 'FLOAT',
    }
    # Tokens for our language model
    tokens = ['LET', 'IDENTIFIER', 'GREATER_OR_EQUAL','LESS_OR_EQUAL', 
    'NOT_EQUAL','COMMENT', 'INTEGER', 'FLOAT' , 'STRING'] + list(keywords.values())

    # Based on documentation we can defined literals to reduced token definitions
    literals = ['+','-','*','/','%','(',')','{','}','>','<',';','=','!']

    # defining tokens
    t_ignore_COMMENT = r'//[^\n]*' # _ignore after to force token to be ignored
    t_NOT_EQUAL = r'!='
    t_GREATER_OR_EQUAL = r'>='
    t_LESS_OR_EQUAL = r'<='
    t_EQUAL_EQUAL = r'=='
    t_ignore = ' \t'  # this ignore spaces

    # with this we create lex object
    def create(self,**kwargs):
        self.lexer = lex.lex(module=self, **kwargs)

    # identifier definition that handles keywords
    def t_IDENTIFIER(self,t, keywords):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        t.type = keywords.get(t.value,'IDENTIFIER')    # checks keywords , if is not a keyword returns 'IDENTIFIER' as default
        # changing value to boolean
        if t.type == 'BOOL':
            t.value = t.value == 'true'
        return t
    # integer definition that makes a python integer
    def t_INTEGER(self,t):
        r'\d+'
        t.value = int(t.value)
        return t
    # float definition that makes a python float
    def t_FLOAT(self, t):
        r'\d+\.\d+'
        t.value = float(t.value)
        return t
    # string definition
    def t_STRING(self , t):
        r'"[^"\n]*"'
        return t    
    # left bracket literal 
    def t_LBRACKET(self,t):
        r'\{'
        t.type = '{'
        return t
     # left bracket literal 
    def t_RBRACKET(self,t):
        r'\}'
        t.type = '}'
        return t
    # track line numbers
    def t_newline(self,t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    # To test outputs
    def test(self,data):
        self.lexer.input(data)
        while True:
             tok = self.lexer.token()
             if not tok:
                 break
             print(tok)