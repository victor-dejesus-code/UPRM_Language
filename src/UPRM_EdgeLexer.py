import ply.lex as lex
class UPRM_EdgeLexer():

    def __init__(self):
        # keywords to handle identifier problem
        self.keywords = {'if' : 'IF','else' : 'ELSE','while' : 'WHILE','func' :'FUNC' ,
        'let' : 'LET','return':'RETURN','bool' : 'BOOL', 'int':'INT','string':'STR','float':'FLT',
         'print': 'PRINT' , 'for':'FOR', 'true':'TRUE' , 'false':'FALSE'}
        # Tokens for our language model
        self.tokens = ['IDENTIFIER', 'GREATER_OR_EQUAL','LESS_OR_EQUAL', 
        'NOT_EQUAL', 'INTEGER', 'FLOAT' , 'STRING','EQUAL_EQUAL', 'MEMORY_SIZE'] + list(self.keywords.values())
        
        # Based on documentation we can defined literals to reduced token definitions
        self.literals = ['+','-','*','/','%','(',')','{','}','>','<',';','=','!','.','@',',','[',']']
        
        # defining tokens
        self.t_ignore_COMMENT = r'//[^\n]*' # _ignore after to force token to be ignored
        self.t_NOT_EQUAL = r'!='
        self.t_GREATER_OR_EQUAL = r'>='
        self.t_LESS_OR_EQUAL = r'<='
        self.t_EQUAL_EQUAL = r'=='
        self.t_ignore = ' \t'  # this ignore spaces

    # with this we create lex object
    def create(self,**kwargs):
        self.lexer = lex.lex(module=self, **kwargs)

    # identifier definition that handles keywords
    def t_IDENTIFIER(self,t):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        t.type = self.keywords.get(t.value,'IDENTIFIER')    # checks keywords , if is not a keyword returns 'IDENTIFIER' as default
        if t.type == 'TRUE':
            t.value = True
        elif t.type == 'FALSE':
            t.value = False
        return t
    
    def t_MEMORY_SIZE(self, t):
        r'\d+\s*(b | kb | mb)'
        return t 
            
    # float definition that makes a python float
    def t_FLOAT(self, t):
        r'\d+\.\d+'
        t.value = float(t.value)
        return t

    # integer definition that makes a python integer
    def t_INTEGER(self,t):
        r'\d+'
        t.value = int(t.value)
        return t
    # string definition
    def t_STRING(self , t):
        r'"[^"\n]*"'
        t.value = t.value[1:-1]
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
    # verifies if there are invalid tokens and specifes the line
    def t_error(self, t):
        if t is None or t.value is None:
            raise lex.LexError('Error: unexpected token at end of input', '')

        ch = t.value[0]
        line = getattr(t, 'lineno', 1)

        if ch == '"':
            remaining = t.lexer.lexdata[t.lexer.lexpos:]
            end_of_line = remaining.find('\n')
            segment = remaining[:end_of_line if end_of_line != -1 else len(remaining)]
            if '"' not in segment[1:]:
                raise lex.LexError(f'Error: malformed string at line {line}', t.value)

        raise lex.LexError(f"Error: unexpected token ‘{ch}’ at line {line}", t.value)

    # To test outputs
    def test(self,data):
        self.lexer.input(data)
        while True:
             tok = self.lexer.token()
             if not tok:
                 break
             print(tok)
