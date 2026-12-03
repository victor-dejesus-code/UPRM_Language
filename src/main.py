import sys
from UPRM_EdgeLexer import UPRM_EdgeLexer
from UPRM_EdgeParser import UPRM_EdgeParser
from UPRM_EdgeInterpreter import UPRM_EdgeInterpreter
import ply.lex as lex
import ply.yacc as yacc


if len(sys.argv) != 2:
    print("missing argument")
    sys.exit(1)

with open(sys.argv[1], 'r') as file:
    content = file.read() 

lexer = UPRM_EdgeLexer()
lexer.create()
parser = UPRM_EdgeParser(lexer=lexer)

try:

    ast = parser.parse(content)
    UPRM_EdgeInterpreter = UPRM_EdgeInterpreter(ast)
    UPRM_EdgeInterpreter.run()
    print("OK (exit code 0)")

except (lex.LexError, SyntaxError) as error:
    print(error.args[0])
    print ("Error: exiting with code 1")