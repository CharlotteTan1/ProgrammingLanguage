# semantic_checker.py
from symbol_table import SymbolTable

class SemanticChecker:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.current_line = 0
    
    def check(self, ast_node):
        """Main entry point for semantic analysis"""
        self.visit(ast_node)
        return self.symbol_table
    
    def visit(self, node):
        """Dispatch to appropriate visit method based on node type"""
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        """Default visitor for unhandled node types"""
        # For nodes with children, visit them
        if hasattr(node, '__dict__'):
            for value in node.__dict__.values():
                if isinstance(value, list):
                    for item in value:
                        if hasattr(item, '__dict__'):
                            self.visit(item)
                elif hasattr(value, '__dict__'):
                    self.visit(value)
    
    def visit_ProgramNode(self, node):
        """Visit program node - process all statements"""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_AssignmentNode(self, node):
        """
        Rule: Assignment id = expr is allowed only if identifier is declared
        Rule: Mark variable as initialized after assignment
        """
        # Visit the value expression first to check for undeclared vars
        self.visit(node.value)
        
        # Get variable name
        var_name = node.target.name
        
        # Rule: Check if variable is declared
        if not self.symbol_table.is_declared(var_name):
            # Implicit declaration (choose this approach)
            # Comment out the next line if you want explicit declaration only
            self.symbol_table.declare(var_name, self.current_line)
        
        # Mark as initialized
        self.symbol_table.set_initialized(var_name, self.current_line)
    
    def visit_IdentifierNode(self, node):
        """
        Rule: Every identifier used in an expression must be declared
        Rule: No variable may be used before initialization
        """
        var_name = node.name
        
        # Check if variable is declared and initialized
        self.symbol_table.is_initialized(var_name, self.current_line)
    
    def visit_IfNode(self, node):
        """
        Rule: Condition must be valid comparison
        Rule: Both branches must be semantically correct
        """
        # Check condition
        self.visit(node.condition)
        
        # Enter new scope for if body (for future scope rules)
        self.symbol_table.enter_scope()
        
        # Check then branch
        self.visit(node.then_branch)
        
        # Exit scope
        self.symbol_table.exit_scope()
        
        # Check else branch if exists
        if node.else_branch:
            self.symbol_table.enter_scope()
            self.visit(node.else_branch)
            self.symbol_table.exit_scope()
    
    def visit_WhileNode(self, node):
        """
        Rule: While condition must be a valid comparison
        Rule: Variables in condition must be declared/initialized
        """
        # Check condition
        self.visit(node.condition)
        
        # Enter new scope for loop body
        self.symbol_table.enter_scope()
        
        # Check body
        self.visit(node.body)
        
        # Exit scope
        self.symbol_table.exit_scope()
    
    def visit_PrintNode(self, node):
        """
        Rule: Print expression must be numeric (automatically true)
        Rule: Variables in print must be declared/initialized
        """
        self.visit(node.expression)
    
    def visit_ConditionNode(self, node):
        """
        Rule: Both sides of comparison must be numeric
        Rule: All variables must be declared/initialized
        """
        self.visit(node.left)
        self.visit(node.right)
        # Type checking is automatic since all values are numeric
    
    def visit_BinaryOpNode(self, node):
        """
        Rule: Both operands must be numeric
        Rule: All variables must be declared/initialized
        """
        self.visit(node.left)
        self.visit(node.right)
        # Type checking is automatic since all values are numeric
    
    def visit_NumberNode(self, node):
        """Number nodes are always valid"""
        pass
    
    def set_line(self, line):
        """Helper to set current line number (if available in AST)"""
        self.current_line = line