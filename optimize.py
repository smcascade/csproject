import tokenize
import sys

class Token:

    def __init__(self, token):
        self.type = token[0]
        self.string = token[1]
        self.line = token[2][0]
        self.nest = 0
    
    def set_nest(self, nest):
        self.nest = nest

    def get_nest(self):
        return self.nest

    def get_type(self):
        return self.type

    def get_string(self):
        special = {
            4: 'NEWLINE', #probably useless
            5: 'INDENT',
            6: 'DEDENT',
            63: 'NL'      #probably useless
        }
        if self.get_type() in special:
            #return special[self.get_type()]
            return ''
        return self.string
    
    def is_whitespace(self):
        ws = {
            4: 'NEWLINE', #probably useless
            5: 'INDENT',
            6: 'DEDENT',
            63: 'NL'      #probably useless
        }
        if self.get_type() in ws:
            return True
        return False

    def get_line(self):
        return self.line
    
    def __str__(self):
        return ("{}, \"{}\", {}".format(self.line, self.string, self.type))
    
    def match(self, type, string):
        if self.type == type and self.string == string:
            return True
        return False
    
    def match_type(self, type):
        if self.type == type:
            return True

tokenlist = []
linelist = []
nest_indices = []
keywords = [] #stack
variables = []
nest_keywords = ['if', 'while', 'elif', 'else', 'class', 'def', 'for', 'try', 'except'] 
loop_keywords = ['while', 'for']
inaccessible_keywords = ['return', 'continue', 'break']


#tokenize py file
nest = 0
with open(sys.argv[1], 'rb') as f:
    
    tokens = tokenize.tokenize(f.readline)
    
    for token in tokens:
        #print(token)
        token_object = Token(token)
        tokenlist.append(token_object)
        if token_object.match_type(5):
            nest = nest + 1
        if token_object.match_type(6):
            nest = nest - 1
        token_object.set_nest(nest)

#removing newlines
for token in tokenlist:
    if token.match_type(4) or token.match_type(63):
        tokenlist.remove(token)


for token in variables:
    print(token.get_string())


#populating linelist
templist = []
line = 0
for token in tokenlist:
    if token.match_type(65): #encoding in line 0
        continue
    if token.get_line() != line:
        linelist.append(tuple(templist))
        templist.clear()
        line = token.get_line()
    templist.append(token)

#locating nests
def find_nest(n, nest):
    skip = n
    for token in tokenlist[n:]:
        #print(tokenlist.index(token), ",", token, tokenlist[skip].get_line())
        if tokenlist.index(token) <= skip:
            continue
        if (token.match_type(1) and token.get_string() in nest_keywords):
            #print('found nest keyword', token.get_string())
            keywords.append(token.get_string())
        if token.match_type(5):
            #print('NEST START AT', token.get_line())
            skip = find_nest(tokenlist.index(token), nest+1)
            continue
        if token.match(6, ''):
            #print('dedent at ', token.get_line(), ', "', keywords[-1], '"', sep="")
            nest_indices.append((tokenlist[n].get_line(), token.get_line(), nest, keywords.pop()))
            return tokenlist.index(token)
        if token.match_type(0):
            return
        
find_nest(0, 0)

#dead code identifier

for nest in nest_indices:
    print('from lines ', nest[0], ' to ', nest[1], ' (', nest[3], '):', sep='')
    searchlines = linelist[nest[0]:nest[1]+1]
    possible_deadcode = (False, -1)
    deadcode = (False, -1)
    for line in searchlines:
        
        for token in line:
            if token.get_nest() == possible_deadcode[1] and possible_deadcode and not token.is_whitespace() :
                
                deadcode = (True, possible_deadcode[1])
                possible_deadcode = (False, -1)
                print('### deadcode detected')
                
            
            if deadcode[0] and token.get_nest() != deadcode[1]:
                print('### end deadcode')
                deadcode = (False, -1)
        
        print(linelist.index(line), ":\t", sep='', end=' ')
        for token in line:
            if token.get_line() == linelist.index(line):
                print(token.get_string(), sep=' ', end=' ')
        print('', sep='', end='\n')

        for token in line:
            if token.get_string() in inaccessible_keywords:
                possible_deadcode = (True, token.get_nest())

    print()


#head recursion detector
recursive_functions = []

#detecting all recursive functions
for nest in nest_indices:
    if nest[3] == 'def':
        searchlines = linelist[nest[0]:nest[1]]
        function_name = linelist[nest[0]-1][1]
        recursive_lines = []
        for line in searchlines:
            for token in line:
                if token.get_string() == function_name.get_string():
                    recursive_lines.append(linelist.index(line))
        
        if recursive_lines:
            recursive_functions.append((nest,recursive_lines,function_name))

#print(recursive_functions)

#finding if each recursive call is a head-recursive call
head_recursive_calls = []
for function in recursive_functions:
    #print(function)
    for line in function[1]:
        remove = False
        on_function_name = False
        templine = []
        for token in list(linelist[line]):
            templine.append(token.get_string())
            
        for token in templine[:]:
            if token == function[2].get_string():
                on_function_name = True
            if token == '(' and on_function_name:
                remove = True
                on_function_name = False
            
            if remove:
                templine.remove(token)
            
            if token == ')':
                remove = False
        #print(templine[templine.index('return')+1:])
        if 'return' in templine and templine[templine.index('return')+1:] == [function[2].get_string()]:
            pass
        else:
            head_recursive_calls.append(line)

if head_recursive_calls:
    for item in head_recursive_calls:
        print('Head-recursion call detected in line ', item, ', recommended to convert to tail-recursion', sep='')
else:
    print('No head-recursive calls detected!')

#frequency reduction detection
assignments = []
for nest in nest_indices:
    if nest[3] in loop_keywords: #if nest is loop
        searchlines = linelist[nest[0]:nest[1]+1]
        for line in searchlines:
            if len(line) > 1 and line[0].match_type(1) and line[1].match(55, '='):
                assignments.append((line, linelist.index(line)))

for line in assignments:
    search_tokens = line[0][2:]
    invariant = True
    for token in search_tokens:
        if token.match_type(1):
            invariant = False
    if invariant:
        print('Invariance inside loop detected in line', line[1])
        

