# code_generator.py
from abc import ABC, abstractmethod
from ast_nodes import *
from lexer import TokenType

class CodeGenerator(ABC):
    """Base class for code generators"""
    
    def __init__(self):
        self.output = []
        self.indent_level = 0
    
    def indent(self):
        self.indent_level += 1
    
    def dedent(self):
        self.indent_level -= 1
    
    def emit(self, code):
        """Emit a line of code with proper indentation"""
        indent_str = "    " * self.indent_level
        self.output.append(f"{indent_str}{code}")
    
    def get_code(self):
        return "\n".join(self.output)
    
    @abstractmethod
    def generate(self, ast):
        pass
    
    def visit(self, node):
        """Dispatch to appropriate visit method"""
        if node is None:
            return ""
        
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")
    
    # Visitor methods for all AST nodes
    @abstractmethod
    def visit_ProgramNode(self, node):
        pass
    
    @abstractmethod
    def visit_AssignmentNode(self, node):
        pass
    
    @abstractmethod
    def visit_IfNode(self, node):
        pass
    
    @abstractmethod
    def visit_WhileNode(self, node):
        pass
    
    @abstractmethod
    def visit_PrintNode(self, node):
        pass
    
    @abstractmethod
    def visit_ConditionNode(self, node):
        pass
    
    @abstractmethod
    def visit_BinaryOpNode(self, node):
        pass
    
    @abstractmethod
    def visit_NumberNode(self, node):
        pass
    
    @abstractmethod
    def visit_IdentifierNode(self, node):
        pass


class PythonCodeGenerator(CodeGenerator):
    """Generates executable Python code"""
    
    def generate(self, ast):
        self.visit(ast)
        return self.get_code()
    
    def visit_ProgramNode(self, node):
        for stmt in node.statements:
            self.visit(stmt)
    
    def visit_AssignmentNode(self, node):
        target = self.visit(node.target)
        value = self.visit(node.value)
        self.emit(f"{target} = {value}")
    
    def visit_IfNode(self, node):
        condition = self.visit(node.condition)
        self.emit(f"if {condition}:")
        self.indent()
        self.visit(node.then_branch)
        self.dedent()
        
        if node.else_branch:
            self.emit("else:")
            self.indent()
            self.visit(node.else_branch)
            self.dedent()
    
    def visit_WhileNode(self, node):
        condition = self.visit(node.condition)
        self.emit(f"while {condition}:")
        self.indent()
        self.visit(node.body)
        self.dedent()
    
    def visit_PrintNode(self, node):
        value = self.visit(node.expression)
        self.emit(f"print({value})")
    
    def visit_ConditionNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_map = {
            TokenType.TOK_GT: ">",
            TokenType.TOK_LT: "<",
            TokenType.TOK_GTE: ">=",
            TokenType.TOK_LTE: "<=",
            TokenType.TOK_EQ: "==",
            TokenType.TOK_NEQ: "!="
        }
        operator = op_map.get(node.operator, "?")
        return f"{left} {operator} {right}"
    
    def visit_BinaryOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_map = {
            TokenType.TOK_PLUS: "+",
            TokenType.TOK_MINUS: "-",
            TokenType.TOK_MUL: "*",
            TokenType.TOK_DIV: "/"
        }
        operator = op_map.get(node.operator, "?")
        return f"({left} {operator} {right})"
    
    def visit_NumberNode(self, node):
        return str(node.value)
    
    def visit_IdentifierNode(self, node):
        return node.name


class CCodeGenerator(CodeGenerator):
    """Generates C code"""
    
    def __init__(self):
        super().__init__()
        self.variables = set()
    
    def generate(self, ast):
        # Collect variables first
        self.collect_variables(ast)
        
        # Generate C code
        self.emit("#include <stdio.h>")
        self.emit("")
        self.emit("int main() {")
        self.indent()
        
        # Declare variables
        if self.variables:
            var_decl = "int " + ", ".join(sorted(self.variables)) + ";"
            self.emit(var_decl)
            self.emit("")
        
        # Generate code for statements
        self.visit(ast)
        
        self.emit("return 0;")
        self.dedent()
        self.emit("}")
        return self.get_code()
    
    def collect_variables(self, node):
        """Collect all variable names from the AST without recursion issues"""
        if isinstance(node, AssignmentNode):
            self.variables.add(node.target.name)
        elif isinstance(node, ProgramNode):
            for stmt in node.statements:
                self.collect_variables(stmt)
        elif isinstance(node, IfNode):
            self.collect_variables(node.condition)
            self.collect_variables(node.then_branch)
            if node.else_branch:
                self.collect_variables(node.else_branch)
        elif isinstance(node, WhileNode):
            self.collect_variables(node.condition)
            self.collect_variables(node.body)
        elif isinstance(node, PrintNode):
            self.collect_variables(node.expression)
        elif isinstance(node, BinaryOpNode):
            self.collect_variables(node.left)
            self.collect_variables(node.right)
        elif isinstance(node, ConditionNode):
            self.collect_variables(node.left)
            self.collect_variables(node.right)
    
    def visit_ProgramNode(self, node):
        for stmt in node.statements:
            self.visit(stmt)
    
    def visit_AssignmentNode(self, node):
        target = self.visit(node.target)
        value = self.visit(node.value)
        self.emit(f"{target} = {value};")
    
    def visit_IfNode(self, node):
        condition = self.visit(node.condition)
        self.emit(f"if ({condition}) {{")
        self.indent()
        self.visit(node.then_branch)
        self.dedent()
        self.emit("}")
        
        if node.else_branch:
            self.emit("else {")
            self.indent()
            self.visit(node.else_branch)
            self.dedent()
            self.emit("}")
    
    def visit_WhileNode(self, node):
        condition = self.visit(node.condition)
        self.emit(f"while ({condition}) {{")
        self.indent()
        self.visit(node.body)
        self.dedent()
        self.emit("}")
    
    def visit_PrintNode(self, node):
        value = self.visit(node.expression)
        self.emit(f'printf("%d\\n", {value});')
    
    def visit_ConditionNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_map = {
            TokenType.TOK_GT: ">",
            TokenType.TOK_LT: "<",
            TokenType.TOK_GTE: ">=",
            TokenType.TOK_LTE: "<=",
            TokenType.TOK_EQ: "==",
            TokenType.TOK_NEQ: "!="
        }
        operator = op_map.get(node.operator, "?")
        return f"{left} {operator} {right}"
    
    def visit_BinaryOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_map = {
            TokenType.TOK_PLUS: "+",
            TokenType.TOK_MINUS: "-",
            TokenType.TOK_MUL: "*",
            TokenType.TOK_DIV: "/"
        }
        operator = op_map.get(node.operator, "?")
        return f"({left} {operator} {right})"
    
    def visit_NumberNode(self, node):
        return str(node.value)
    
    def visit_IdentifierNode(self, node):
        return node.name


class VMCodeGenerator(CodeGenerator):
    """Generates bytecode for a custom virtual machine"""
    
    def __init__(self):
        super().__init__()
        self.bytecode = []
        self.labels = {}
        self.label_counter = 0
        self.variables = {}
        self.next_var_addr = 0
        self.temp_counter = 0
    
    def new_label(self):
        label = f"L{self.label_counter}"
        self.label_counter += 1
        return label
    
    def new_temp(self):
        temp = f"T{self.temp_counter}"
        self.temp_counter += 1
        return temp
    
    def emit_bytecode(self, instruction, *args):
        """Emit a bytecode instruction"""
        if args:
            self.bytecode.append(f"{instruction} {' '.join(map(str, args))}")
        else:
            self.bytecode.append(instruction)
    
    def get_bytecode(self):
        return "\n".join(self.bytecode)
    
    def generate(self, ast):
        self.visit(ast)
        self.emit_bytecode("HALT")
        return self.get_bytecode()
    
    def get_var_address(self, name):
        """Get or assign memory address for variable"""
        if name not in self.variables:
            self.variables[name] = self.next_var_addr
            self.next_var_addr += 1
        return self.variables[name]
    
    def visit_ProgramNode(self, node):
        for stmt in node.statements:
            self.visit(stmt)
    
    def visit_AssignmentNode(self, node):
        addr = self.get_var_address(node.target.name)
        self.visit(node.value)
        self.emit_bytecode("STORE", addr)
    
    def visit_IfNode(self, node):
        else_label = self.new_label()
        end_label = self.new_label()
        
        # Generate condition code that jumps to else if false
        self.visit_ConditionForJump(node.condition, else_label)
        
        # Then branch
        self.visit(node.then_branch)
        self.emit_bytecode("JUMP", end_label)
        
        # Else branch (if exists)
        self.emit_bytecode(f"{else_label}:")
        if node.else_branch:
            self.visit(node.else_branch)
        
        self.emit_bytecode(f"{end_label}:")
    
    def visit_WhileNode(self, node):
        start_label = self.new_label()
        end_label = self.new_label()
        
        self.emit_bytecode(f"{start_label}:")
        self.visit_ConditionForJump(node.condition, end_label)
        self.visit(node.body)
        self.emit_bytecode("JUMP", start_label)
        self.emit_bytecode(f"{end_label}:")
    
    def visit_ConditionForJump(self, condition, target_label):
        """Generate code for condition that jumps to target_label if false"""
        # Evaluate left and right expressions
        left_temp = self.new_temp()
        right_temp = self.new_temp()
        
        self.visit(condition.left)
        self.emit_bytecode("POP", left_temp)
        
        self.visit(condition.right)
        self.emit_bytecode("POP", right_temp)
        
        op_map = {
            TokenType.TOK_GT: "JLE",  # Jump if less or equal (not >)
            TokenType.TOK_LT: "JGE",  # Jump if greater or equal (not <)
            TokenType.TOK_GTE: "JLT", # Jump if less (not >=)
            TokenType.TOK_LTE: "JGT", # Jump if greater (not <=)
            TokenType.TOK_EQ: "JNE",  # Jump if not equal
            TokenType.TOK_NEQ: "JE"   # Jump if equal
        }
        
        jump_op = op_map.get(condition.operator, "JMP")
        self.emit_bytecode(jump_op, left_temp, right_temp, target_label)
    
    def visit_PrintNode(self, node):
        self.visit(node.expression)
        self.emit_bytecode("PRINT")
    
    def visit_ConditionNode(self, node):
        """For expression context, return comparison result"""
        left = self.new_temp()
        right = self.new_temp()
        result = self.new_temp()
        
        self.visit(node.left)
        self.emit_bytecode("POP", left)
        
        self.visit(node.right)
        self.emit_bytecode("POP", right)
        
        op_map = {
            TokenType.TOK_GT: "GT",
            TokenType.TOK_LT: "LT",
            TokenType.TOK_GTE: "GTE",
            TokenType.TOK_LTE: "LTE",
            TokenType.TOK_EQ: "EQ",
            TokenType.TOK_NEQ: "NEQ"
        }
        op = op_map.get(node.operator)
        self.emit_bytecode(op, left, right, result)
        self.emit_bytecode("PUSH", result)
        return result
    
    def visit_BinaryOpNode(self, node):
        result = self.new_temp()
        left = self.new_temp()
        right = self.new_temp()
        
        self.visit(node.left)
        self.emit_bytecode("POP", left)
        
        self.visit(node.right)
        self.emit_bytecode("POP", right)
        
        op_map = {
            TokenType.TOK_PLUS: "ADD",
            TokenType.TOK_MINUS: "SUB",
            TokenType.TOK_MUL: "MUL",
            TokenType.TOK_DIV: "DIV"
        }
        op = op_map.get(node.operator)
        self.emit_bytecode(op, left, right, result)
        self.emit_bytecode("PUSH", result)
        return result
    
    def visit_NumberNode(self, node):
        temp = self.new_temp()
        self.emit_bytecode("LOAD_CONST", node.value, temp)
        self.emit_bytecode("PUSH", temp)
        return temp
    
    def visit_IdentifierNode(self, node):
        addr = self.get_var_address(node.name)
        temp = self.new_temp()
        self.emit_bytecode("LOAD", addr, temp)
        self.emit_bytecode("PUSH", temp)
        return temp