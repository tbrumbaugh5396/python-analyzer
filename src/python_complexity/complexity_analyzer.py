"""
Complexity Analyzer Module
Analyzes time and space complexity of Python algorithms and code structures.
"""

import ast
import re
from typing import Dict, Any, List


class ComplexityAnalyzer:
    """Analyzes the algorithmic complexity of Python code."""
    
    def __init__(self):
        self.complexity_patterns = {
            # Time complexity patterns
            'O(1)':       ['direct_access', 'arithmetic', 'comparison'],
            'O(log n)':   ['binary_search', 'tree_traversal', 'divide_conquer'],
            'O(n)':       ['linear_search', 'single_loop', 'list_iteration'],
            'O(n log n)': ['merge_sort', 'heap_sort', 'efficient_sort'],
            'O(n²)':      ['nested_loops', 'bubble_sort', 'selection_sort'],
            'O(n³)':      ['triple_nested_loops', 'matrix_multiplication'],
            'O(2^n)':     ['recursive_fibonacci', 'subset_generation'],
            'O(n!)':      ['permutation_generation', 'traveling_salesman']
        }
        
    def analyze_complexity(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze the complexity of a Python file.
        
        Args:
            file_path: Path to the Python file to analyze
            
        Returns:
            Dictionary containing complexity analysis results
        """
        results = {
            'file_path':                file_path,
            'overall_time_complexity':  'O(1)',
            'overall_space_complexity': 'O(1)',
            'function_complexities':    [],
            'class_complexities':       [],
            'complexity_hotspots':      [],
            'recommendations':          [],
            'errors':                   []
        }
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            tree = ast.parse(content)
            
            # Analyze functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_complexity = self._analyze_function_complexity(node, content)
                    results['function_complexities'].append(func_complexity)
                    
                elif isinstance(node, ast.ClassDef):
                    class_complexity = self._analyze_class_complexity(node, content)
                    results['class_complexities'].append(class_complexity)
                    
            # Determine overall complexity
            results['overall_time_complexity'] = self._determine_overall_complexity(
                results['function_complexities'], 'time_complexity'
            )
            results['overall_space_complexity'] = self._determine_overall_complexity(
                results['function_complexities'], 'space_complexity'
            )
            
            # Find complexity hotspots
            results['complexity_hotspots'] = self._find_complexity_hotspots(results['function_complexities'])
            
            # Generate recommendations
            results['recommendations'] = self._generate_recommendations(results)
            
        except Exception as e:
            results['errors'].append(f"Complexity analysis error: {str(e)}")
            
        return results
        
    def _analyze_function_complexity(self, func_node: ast.FunctionDef, content: str) -> Dict[str, Any]:
        """Analyze the complexity of a single function."""
        func_info = {
            'name':                 func_node.name,
            'line_start':           func_node.lineno,
            'line_end':             self._get_end_line(func_node),
            'time_complexity':      'O(1)',
            'space_complexity':     'O(1)',
            'cyclomatic_complexity': 1,
            'loop_nesting_depth':    0,
            'recursive_calls':       0,
            'data_structures_used':  [],
            'algorithm_patterns':    [],
            'bottlenecks':           [],
            'details':               {}
        }
        
        try:
            # Analyze control flow complexity
            func_info['cyclomatic_complexity'] = self._calculate_cyclomatic_complexity(func_node)
            
            # Analyze loop structures
            loop_analysis = self._analyze_loops(func_node)
            func_info['loop_nesting_depth'] = loop_analysis['max_nesting']
            func_info['time_complexity'] = loop_analysis['time_complexity']
            
            # Analyze space usage
            space_analysis = self._analyze_space_complexity(func_node)
            func_info['space_complexity'] = space_analysis['complexity']
            func_info['data_structures_used'] = space_analysis['data_structures']
            
            # Check for recursion
            func_info['recursive_calls'] = self._count_recursive_calls(func_node)
            if func_info['recursive_calls'] > 0:
                func_info['time_complexity'] = self._analyze_recursive_complexity(func_node)
                
            # Identify algorithm patterns
            func_info['algorithm_patterns'] = self._identify_algorithm_patterns(func_node)
            
            # Find performance bottlenecks
            func_info['bottlenecks'] = self._find_function_bottlenecks(func_node)
            
            # Additional details
            func_info['details'] = {
                'parameter_count': len(func_node.args.args),
                'return_statements': len([n for n in ast.walk(func_node) if isinstance(n, ast.Return)]),
                'function_calls': len([n for n in ast.walk(func_node) if isinstance(n, ast.Call)]),
                'conditional_statements': len([n for n in ast.walk(func_node) 
                                             if isinstance(n, (ast.If, ast.While, ast.For))]),
            }
            
        except Exception as e:
            func_info['errors'] = [f"Function analysis error: {str(e)}"]
            
        return func_info
        
    def _analyze_class_complexity(self, class_node: ast.ClassDef, content: str) -> Dict[str, Any]:
        """Analyze the complexity of a class."""
        class_info = {
            'name': class_node.name,
            'line_start': class_node.lineno,
            'line_end': self._get_end_line(class_node),
            'method_count': 0,
            'average_method_complexity': 'O(1)',
            'worst_method_complexity': 'O(1)',
            'inheritance_depth': 0,
            'methods': [],
            'complexity_score': 0
        }
        
        try:
            methods = [node for node in class_node.body if isinstance(node, ast.FunctionDef)]
            class_info['method_count'] = len(methods)
            
            method_complexities = []
            for method in methods:
                method_complexity = self._analyze_function_complexity(method, content)
                class_info['methods'].append(method_complexity)
                method_complexities.append(method_complexity['time_complexity'])
                
            if method_complexities:
                class_info['average_method_complexity'] = self._average_complexity(method_complexities)
                class_info['worst_method_complexity'] = self._worst_complexity(method_complexities)
                
            # Calculate inheritance depth
            class_info['inheritance_depth'] = len(class_node.bases)
            
            # Calculate overall complexity score
            class_info['complexity_score'] = self._calculate_class_complexity_score(class_info)
            
        except Exception as e:
            class_info['errors'] = [f"Class analysis error: {str(e)}"]
            
        return class_info
        
    def _calculate_cyclomatic_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity of a code block."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try, ast.With)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
            elif isinstance(child, (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
                complexity += 1
                
        return complexity
        
    def _analyze_loops(self, node: ast.AST) -> Dict[str, Any]:
        """Analyze loop structures and their complexity."""
        loop_info = {
            'max_nesting': 0,
            'time_complexity': 'O(1)',
            'loops': []
        }
        
        def analyze_nesting(node, depth=0):
            max_depth = depth
            
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.For, ast.While)):
                    current_depth = depth + 1
                    max_depth = max(max_depth, current_depth)
                    
                    # Analyze the loop
                    loop_analysis = {
                        'type': 'for' if isinstance(child, ast.For) else 'while',
                        'depth': current_depth,
                        'line': child.lineno
                    }
                    loop_info['loops'].append(loop_analysis)
                    
                    # Recurse into the loop body
                    max_depth = max(max_depth, analyze_nesting(child, current_depth))
                else:
                    max_depth = max(max_depth, analyze_nesting(child, depth))
                    
            return max_depth
            
        loop_info['max_nesting'] = analyze_nesting(node)
        
        # Determine time complexity based on nesting
        if loop_info['max_nesting'] == 0:
            loop_info['time_complexity'] = 'O(1)'
        elif loop_info['max_nesting'] == 1:
            loop_info['time_complexity'] = 'O(n)'
        elif loop_info['max_nesting'] == 2:
            loop_info['time_complexity'] = 'O(n²)'
        elif loop_info['max_nesting'] == 3:
            loop_info['time_complexity'] = 'O(n³)'
        else:
            loop_info['time_complexity'] = f'O(n^{loop_info["max_nesting"]})'
            
        return loop_info
        
    def _analyze_space_complexity(self, node: ast.AST) -> Dict[str, Any]:
        """Analyze space complexity and data structure usage."""
        space_info = {
            'complexity': 'O(1)',
            'data_structures': [],
            'memory_allocations': 0
        }
        
        data_structures = set()
        memory_allocations = 0
        
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    func_name = child.func.id
                    if func_name in ['list', 'dict', 'set', 'tuple']:
                        data_structures.add(func_name)
                        memory_allocations += 1
                    elif func_name in ['range']:
                        # Range can indicate O(n) space if used in list comprehension
                        pass
                        
            elif isinstance(child, (ast.ListComp, ast.DictComp, ast.SetComp)):
                data_structures.add('comprehension')
                memory_allocations += 1
                space_info['complexity'] = 'O(n)'  # Comprehensions typically use O(n) space
                
            elif isinstance(child, ast.List):
                if len(child.elts) > 0:
                    memory_allocations += 1
                    
        space_info['data_structures'] = list(data_structures)
        space_info['memory_allocations'] = memory_allocations
        
        # Determine space complexity
        if memory_allocations == 0:
            space_info['complexity'] = 'O(1)'
        elif any(ds in data_structures for ds in ['list', 'dict', 'set', 'comprehension']):
            space_info['complexity'] = 'O(n)'
        else:
            space_info['complexity'] = 'O(1)'
            
        return space_info
        
    def _count_recursive_calls(self, func_node: ast.FunctionDef) -> int:
        """Count recursive calls in a function."""
        func_name = func_node.name
        recursive_calls = 0
        
        for node in ast.walk(func_node):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == func_name:
                    recursive_calls += 1
                    
        return recursive_calls
        
    def _analyze_recursive_complexity(self, func_node: ast.FunctionDef) -> str:
        """Analyze complexity of recursive functions."""
        # Simple heuristics for common recursive patterns
        func_name = func_node.name.lower()
        
        # Check for common patterns
        if 'fibonacci' in func_name or 'fib' in func_name:
            return 'O(2^n)'
        elif 'factorial' in func_name or 'fact' in func_name:
            return 'O(n)'
        elif any(word in func_name for word in ['binary', 'search', 'divide']):
            return 'O(log n)'
        else:
            # Default recursive complexity
            recursive_calls = self._count_recursive_calls(func_node)
            if recursive_calls == 1:
                return 'O(n)'  # Linear recursion
            elif recursive_calls == 2:
                return 'O(2^n)'  # Binary recursion
            else:
                return f'O({recursive_calls}^n)'
                
    def _identify_algorithm_patterns(self, func_node: ast.FunctionDef) -> List[str]:
        """Identify common algorithm patterns."""
        patterns = []
        
        # Check function name for clues
        func_name = func_node.name.lower()
        
        if any(word in func_name for word in ['sort', 'merge', 'quick', 'bubble', 'heap']):
            patterns.append('sorting')
        if any(word in func_name for word in ['search', 'find', 'binary']):
            patterns.append('searching')
        if any(word in func_name for word in ['recursive', 'recurse']):
            patterns.append('recursion')
        if any(word in func_name for word in ['dynamic', 'dp', 'memo']):
            patterns.append('dynamic_programming')
        if any(word in func_name for word in ['graph', 'tree', 'traverse']):
            patterns.append('graph_traversal')
            
                    # Analyze code structure for patterns
            try:
                # Get source code for pattern analysis
                source_lines = ""
                if hasattr(func_node, 'lineno'):
                    # This is a simplified approach - in practice, you'd need the source file
                    source_lines = func_name.lower()
            except Exception:
                source_lines = func_name.lower()
        
        if 'divide' in source_lines and 'conquer' in source_lines:
            patterns.append('divide_and_conquer')
        if re.search(r'cache|memo', source_lines, re.IGNORECASE):
            patterns.append('memoization')
            
        return patterns
        
    def _find_function_bottlenecks(self, func_node: ast.FunctionDef) -> List[Dict[str, Any]]:
        """Find potential performance bottlenecks in a function."""
        bottlenecks = []
        
        for node in ast.walk(func_node):
            # Nested loops
            if isinstance(node, (ast.For, ast.While)):
                nested_loops = 0
                for child in ast.walk(node):
                    if isinstance(child, (ast.For, ast.While)) and child != node:
                        nested_loops += 1
                        
                if nested_loops > 0:
                    bottlenecks.append({
                        'type': 'nested_loops',
                        'severity': 'high' if nested_loops > 1 else 'medium',
                        'line': node.lineno,
                        'description': f'Nested loop with {nested_loops + 1} levels'
                    })
                    
            # String concatenation in loops
            elif isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add):
                # Check if we're inside a loop
                parent = node
                in_loop = False
                while hasattr(parent, 'parent'):
                    parent = parent.parent
                    if isinstance(parent, (ast.For, ast.While)):
                        in_loop = True
                        break
                        
                if in_loop:
                    bottlenecks.append({
                        'type': 'string_concatenation_in_loop',
                        'severity': 'medium',
                        'line': node.lineno,
                        'description': 'String concatenation inside loop (consider using join())'
                    })
                    
        return bottlenecks
        
    def _determine_overall_complexity(self, function_complexities: List[Dict], complexity_type: str) -> str:
        """Determine overall complexity from function complexities."""
        if not function_complexities:
            return 'O(1)'
            
        complexities = [func[complexity_type] for func in function_complexities 
                       if complexity_type in func]
        
        if not complexities:
            return 'O(1)'
            
        return self._worst_complexity(complexities)
        
    def _worst_complexity(self, complexities: List[str]) -> str:
        """Find the worst (highest) complexity from a list."""
        complexity_order = {
            'O(1)': 0,
            'O(log n)': 1,
            'O(n)': 2,
            'O(n log n)': 3,
            'O(n²)': 4,
            'O(n³)': 5,
            'O(2^n)': 6,
            'O(n!)': 7
        }
        
        worst = 'O(1)'
        worst_value = 0
        
        for complexity in complexities:
            value = complexity_order.get(complexity, 0)
            if value > worst_value:
                worst = complexity
                worst_value = value
                
        return worst
        
    def _average_complexity(self, complexities: List[str]) -> str:
        """Calculate average complexity (simplified)."""
        # For simplicity, return the most common complexity
        if not complexities:
            return 'O(1)'
            
        from collections import Counter
        counter = Counter(complexities)
        return counter.most_common(1)[0][0]
        
    def _find_complexity_hotspots(self, function_complexities: List[Dict]) -> List[Dict[str, Any]]:
        """Find functions with high complexity that need attention."""
        hotspots = []
        
        high_complexity = ['O(n²)', 'O(n³)', 'O(2^n)', 'O(n!)']
        
        for func in function_complexities:
            if func.get('time_complexity') in high_complexity:
                hotspots.append({
                    'function': func['name'],
                    'line': func['line_start'],
                    'time_complexity': func['time_complexity'],
                    'space_complexity': func['space_complexity'],
                    'cyclomatic_complexity': func['cyclomatic_complexity'],
                    'priority': 'high' if func['time_complexity'] in ['O(2^n)', 'O(n!)'] else 'medium'
                })
            elif func.get('cyclomatic_complexity', 0) > 10:
                hotspots.append({
                    'function': func['name'],
                    'line': func['line_start'],
                    'cyclomatic_complexity': func['cyclomatic_complexity'],
                    'priority': 'medium',
                    'issue': 'high_cyclomatic_complexity'
                })
                
        return sorted(hotspots, key=lambda x: x.get('priority') == 'high', reverse=True)
        
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate optimization recommendations based on analysis."""
        recommendations = []
        
        # Check overall complexity
        if results['overall_time_complexity'] in ['O(n²)', 'O(n³)']:
            recommendations.append(
                f"Consider optimizing algorithms with {results['overall_time_complexity']} complexity. "
                "Look for opportunities to use more efficient algorithms or data structures."
            )
            
        if results['overall_time_complexity'] in ['O(2^n)', 'O(n!)']:
            recommendations.append(
                f"Critical: {results['overall_time_complexity']} complexity detected. "
                "Consider using dynamic programming, memoization, or iterative approaches."
            )
            
        # Check for hotspots
        high_priority_hotspots = [h for h in results['complexity_hotspots'] if h.get('priority') == 'high']
        if high_priority_hotspots:
            recommendations.append(
                f"High priority: {len(high_priority_hotspots)} function(s) with exponential complexity. "
                "These should be optimized first."
            )
            
        # Check for common issues
        for func in results['function_complexities']:
            if func.get('loop_nesting_depth', 0) > 2:
                recommendations.append(
                    f"Function '{func['name']}' has deeply nested loops ({func['loop_nesting_depth']} levels). "
                    "Consider restructuring or using more efficient algorithms."
                )
                
            if func.get('cyclomatic_complexity', 0) > 15:
                recommendations.append(
                    f"Function '{func['name']}' has high cyclomatic complexity ({func['cyclomatic_complexity']}). "
                    "Consider breaking it into smaller functions."
                )
                
        if not recommendations:
            recommendations.append("No major complexity issues detected. Code appears to be well-optimized.")
            
        return recommendations
        
    def _get_end_line(self, node: ast.AST) -> int:
        """Get the end line number of an AST node."""
        if hasattr(node, 'end_lineno') and node.end_lineno:
            return node.end_lineno
        elif hasattr(node, 'lineno'):
            return node.lineno
        else:
            return 0
            
    def _calculate_class_complexity_score(self, class_info: Dict[str, Any]) -> int:
        """Calculate a complexity score for a class."""
        score = 0
        
        # Base score for method count
        score += class_info['method_count'] * 2
        
        # Add points for inheritance
        score += class_info['inheritance_depth'] * 5
        
        # Add points based on method complexities
        complexity_scores = {
            'O(1)': 1,
            'O(log n)': 2,
            'O(n)': 3,
            'O(n log n)': 4,
            'O(n²)': 6,
            'O(n³)': 8,
            'O(2^n)': 10,
            'O(n!)': 12
        }
        
        if class_info['worst_method_complexity'] in complexity_scores:
            score += complexity_scores[class_info['worst_method_complexity']] * 3
            
        return score 