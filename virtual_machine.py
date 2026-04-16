# virtual_machine.py
class VirtualMachine:
    """A simple stack-based virtual machine"""
    
    def __init__(self):
        self.memory = {}  # Variable memory
        self.temps = {}   # Temporary variables
        self.stack = []   # Operand stack
        self.pc = 0       # Program counter
        self.running = True
    
    def load_program(self, bytecode):
        """Load bytecode program"""
        self.instructions = []
        self.labels = {}
        
        # Parse bytecode
        for line_num, line in enumerate(bytecode.split('\n')):
            line = line.strip()
            if not line:
                continue
            
            if line.endswith(':'):
                # Label
                label = line[:-1]
                self.labels[label] = len(self.instructions)
            else:
                # Instruction
                parts = line.split()
                op = parts[0]
                args = parts[1:] if len(parts) > 1 else []
                self.instructions.append((op, args))
    
    def run(self):
        """Execute the loaded program"""
        self.pc = 0
        self.stack = []
        self.memory = {}
        self.temps = {}
        self.running = True
        
        while self.running and self.pc < len(self.instructions):
            op, args = self.instructions[self.pc]
            self.execute_instruction(op, args)
            self.pc += 1
    
    def get_value(self, arg):
        """Get value from constant or temporary variable"""
        if arg.startswith('T'):
            return self.temps.get(arg, 0)
        else:
            return int(arg)
    
    def execute_instruction(self, op, args):
        """Execute a single instruction"""
        
        if op == "LOAD_CONST":
            # Load constant into temporary
            value = int(args[0])
            temp = args[1]
            self.temps[temp] = value
        
        elif op == "LOAD":
            # Load variable into temporary
            addr = int(args[0])
            temp = args[1]
            self.temps[temp] = self.memory.get(addr, 0)
        
        elif op == "STORE":
            # Store top of stack to memory
            addr = int(args[0])
            value = self.stack.pop()
            self.memory[addr] = value
        
        elif op == "PUSH":
            # Push temporary value onto stack
            temp = args[0]
            self.stack.append(self.temps.get(temp, 0))
        
        elif op == "POP":
            # Pop stack into temporary
            temp = args[0]
            if self.stack:
                self.temps[temp] = self.stack.pop()
            else:
                self.temps[temp] = 0
        
        elif op == "ADD":
            # Add two temporaries
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = left + right
        
        elif op == "SUB":
            # Subtract two temporaries
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = left - right
        
        elif op == "MUL":
            # Multiply two temporaries
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = left * right
        
        elif op == "DIV":
            # Divide two temporaries
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            if right != 0:
                self.temps[result] = left // right
            else:
                self.temps[result] = 0
                print("Error: Division by zero")
        
        elif op == "GT":
            # Greater than
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left > right else 0
        
        elif op == "LT":
            # Less than
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left < right else 0
        
        elif op == "GTE":
            # Greater than or equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left >= right else 0
        
        elif op == "LTE":
            # Less than or equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left <= right else 0
        
        elif op == "EQ":
            # Equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left == right else 0
        
        elif op == "NEQ":
            # Not equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            result = args[2]
            self.temps[result] = 1 if left != right else 0
        
        elif op == "JUMP":
            # Unconditional jump
            label = args[0]
            self.pc = self.labels[label] - 1
        
        elif op == "JE":
            # Jump if equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left == right:
                self.pc = self.labels[label] - 1
        
        elif op == "JNE":
            # Jump if not equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left != right:
                self.pc = self.labels[label] - 1
        
        elif op == "JGT":
            # Jump if greater than
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left > right:
                self.pc = self.labels[label] - 1
        
        elif op == "JGE":
            # Jump if greater or equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left >= right:
                self.pc = self.labels[label] - 1
        
        elif op == "JLT":
            # Jump if less than
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left < right:
                self.pc = self.labels[label] - 1
        
        elif op == "JLE":
            # Jump if less or equal
            left = self.get_value(args[0])
            right = self.get_value(args[1])
            label = args[2]
            if left <= right:
                self.pc = self.labels[label] - 1
        
        elif op == "PRINT":
            # Print top of stack
            if self.stack:
                value = self.stack.pop()
                print(value)
        
        elif op == "HALT":
            # Stop execution
            self.running = False
        
        else:
            print(f"Unknown instruction: {op}")