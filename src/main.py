import sys
from UPRM_EdgeLexer import UPRM_EdgeLexer
from UPRM_EdgeParser import UPRM_EdgeParser
from UPRM_EdgeInterpreter import UPRM_EdgeInterpreter
from UPRM_EdgeMemoryAwareObject import *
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
    interpreter = UPRM_EdgeInterpreter(ast)
    interpreter.run()

except (lex.LexError, SyntaxError) as error:
    print(str(error), file=sys.stderr)

except MemoryBudgetError as error:
    print("ERROR (memory budget exceeded)", flush=True)

except ZeroDivisionError:
    print("ERROR (division by zero)")

except UndefinedFunctionError:
    print("ERROR (undefined function)")

except NameError:
    print("ERROR (undefined variable)")

except WrongArgumentCountError:
    print("ERROR (wrong number of arguments)")

except (ValueError, TypeError, IndexError) as error:
    print(f"Error: {error}", file=sys.stderr)
