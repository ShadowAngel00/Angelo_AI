"""
AI Service for handling OpenAI API calls and web searches.
"""

import os
import json
import requests
from typing import Dict, List, Optional

# Try to import optional dependencies
try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

try:
    from dotenv import load_dotenv
    load_dotenv()
    HAS_DOTENV = True
except ImportError:
    HAS_DOTENV = False

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False

class AIService:
    """Service for AI operations including OpenAI API and web search."""
    
    def __init__(self, api_key: str = None):
        """Initialize the AI service with API key."""
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        self.is_openrouter = os.getenv('USE_OPENROUTER', 'false').lower() == 'true'
        
        if not HAS_OPENAI or not self.api_key:
            return
        
        try:
            # Check if it's an xAI API key (starts with 'xai-')
            if self.api_key.startswith('xai-'):
                # Initialize xAI client
                self.client = openai.OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.x.ai/v1"
                )
            elif self.is_openrouter:
                # Initialize OpenRouter client
                self.client = openai.OpenAI(
                    api_key=self.api_key,
                    base_url="https://openrouter.ai/api/v1"
                )
            else:
                # Initialize OpenAI client
                self.client = openai.OpenAI(api_key=self.api_key)
        except Exception as e:
            self.client = None
        
    def generate_response(self, messages: List[Dict[str, str]], tools: List = None) -> str:
        """
        Generate a response using OpenAI API.
        
        Args:
            messages: List of conversation messages
            tools: Available tools for the AI to use
            
        Returns:
            AI generated response
        """
        if not self.client:
            return "OpenAI API not available. Please check your API key and installation."
        
        try:
            # Prepare the messages for OpenAI
            openai_messages = []
            for msg in messages:
                openai_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Add system message if not present
            if not any(msg["role"] == "system" for msg in openai_messages):
                openai_messages.insert(0, {
                    "role": "system",
                    "content": "You are Angelo's AI assistant. You can help with various tasks including creating websites, file operations, terminal commands, and answering questions. Use the available tools when needed."
                })
            
            # Prepare tools for OpenAI
            openai_tools = []
            if tools:
                for tool in tools:
                    if hasattr(tool, 'func'):
                        # Convert function tool to OpenAI format
                        func = tool.func
                        tool_def = {
                            "type": "function",
                            "function": {
                                "name": func.__name__,
                                "description": func.__doc__ or f"Tool: {func.__name__}",
                                "parameters": self._get_function_parameters(func)
                            }
                        }
                        openai_tools.append(tool_def)
            
            # Determine the model based on API key type and provider
            if self.api_key.startswith('xai-'):
                model = "grok-4-fast"
            elif self.is_openrouter:
                # Use x-ai/grok-4-fast:free model through OpenRouter
                model = "x-ai/grok-4-fast:free"
            else:
                model = "gpt-4"
            
            # Make API call with optimized parameters for speed
            response = self.client.chat.completions.create(
                model=model,
                messages=openai_messages,
                tools=openai_tools if openai_tools else None,
                tool_choice="auto" if openai_tools else None,
                temperature=0.3,  # Lower temperature for faster, more focused responses
                max_tokens=1000,  # Reduced tokens for faster generation
                stream=False  # Disable streaming for faster completion
            )
            
            # Handle tool calls if present
            message = response.choices[0].message
            if message.tool_calls:
                # Execute tool calls
                for tool_call in message.tool_calls:
                    if tool_call.type == "function":
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)
                        
                        # Find and execute the function
                        for tool in tools:
                            if hasattr(tool, 'func') and tool.func.__name__ == function_name:
                                try:
                                    result = tool.func(**function_args)
                                    return f"✅ {function_name} eseguito con successo!\n\n{result}"
                                except Exception as e:
                                    return f"❌ Errore nell'esecuzione di {function_name}: {str(e)}"
                
                return "Tool calls executed successfully."
            
            return message.content or "I'm sorry, I couldn't generate a response."
            
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _get_function_parameters(self, func) -> Dict:
        """Extract function parameters for OpenAI tools format."""
        import inspect
        
        sig = inspect.signature(func)
        properties = {}
        required = []
        
        for name, param in sig.parameters.items():
            param_info = {
                "type": "string"  # Default type
            }
            
            # Map Python types to JSON schema types
            if param.annotation != inspect.Parameter.empty:
                if param.annotation == int:
                    param_info["type"] = "integer"
                elif param.annotation == float:
                    param_info["type"] = "number"
                elif param.annotation == bool:
                    param_info["type"] = "boolean"
                elif param.annotation == list:
                    param_info["type"] = "array"
            
            if param.default == inspect.Parameter.empty:
                required.append(name)
            
            properties[name] = param_info
        
        return {
            "type": "object",
            "properties": properties,
            "required": required
        }
    
    def web_search(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """
        Perform web search and return results.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of search results with title, url, and snippet
        """
        try:
            if not HAS_BS4:
                # Fallback to simple search without BeautifulSoup
                return [{"error": "Web search requires BeautifulSoup4. Install with: pip install beautifulsoup4"}]
            
            # Use DuckDuckGo search (no API key required)
            search_url = "https://html.duckduckgo.com/html/"
            params = {
                'q': query,
                'kl': 'it-it'  # Italian results
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(search_url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # Parse DuckDuckGo results
            result_elements = soup.find_all('div', class_='result')[:max_results]
            
            for element in result_elements:
                try:
                    title_elem = element.find('a', class_='result__a')
                    snippet_elem = element.find('a', class_='result__snippet')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        url = title_elem.get('href', '')
                        snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                        
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet
                        })
                except Exception:
                    continue
            
            return results
            
        except Exception as e:
            return [{"error": f"Search failed: {str(e)}"}]
    
    def advanced_web_search(self, query: str, max_results: int = 10) -> Dict[str, any]:
        """
        Perform advanced web search with multiple sources and data extraction.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with comprehensive search results
        """
        try:
            results = {
                'query': query,
                'sources': [],
                'summary': '',
                'key_facts': [],
                'related_topics': [],
                'timestamp': __import__('datetime').datetime.now().isoformat()
            }
            
            # Search multiple sources
            search_queries = [
                query,
                f"{query} tutorial",
                f"{query} guide",
                f"{query} examples",
                f"{query} best practices"
            ]
            
            all_results = []
            for search_query in search_queries[:3]:  # Limit to avoid too many requests
                search_results = self.web_search(search_query, max_results=3)
                if search_results and 'error' not in search_results[0]:
                    all_results.extend(search_results)
            
            # Remove duplicates and limit results
            seen_urls = set()
            unique_results = []
            for result in all_results:
                if result.get('url') not in seen_urls:
                    seen_urls.add(result['url'])
                    unique_results.append(result)
                    if len(unique_results) >= max_results:
                        break
            
            results['sources'] = unique_results
            
            # Extract key facts and generate summary
            if unique_results:
                results['summary'] = self._generate_search_summary(unique_results, query)
                results['key_facts'] = self._extract_key_facts(unique_results, query)
                results['related_topics'] = self._extract_related_topics(unique_results, query)
            
            return results
            
        except Exception as e:
            return {
                'query': query,
                'error': f"Advanced search failed: {str(e)}",
                'sources': [],
                'summary': '',
                'key_facts': [],
                'related_topics': []
            }
    
    def _generate_search_summary(self, results: List[Dict[str, str]], query: str) -> str:
        """Generate a summary from search results."""
        try:
            snippets = [result.get('snippet', '') for result in results if result.get('snippet')]
            if not snippets:
                return f"Informazioni trovate per '{query}' ma senza dettagli specifici."
            
            # Combine snippets and create summary
            combined_text = ' '.join(snippets[:5])  # Use first 5 snippets
            words = combined_text.split()
            
            # Create a concise summary
            if len(words) > 100:
                summary_words = words[:100]
                summary = ' '.join(summary_words) + "..."
            else:
                summary = ' '.join(words)
            
            return f"Riepilogo per '{query}': {summary}"
            
        except Exception:
            return f"Informazioni trovate per '{query}' ma impossibile generare riepilogo."
    
    def _extract_key_facts(self, results: List[Dict[str, str]], query: str) -> List[str]:
        """Extract key facts from search results."""
        try:
            facts = []
            for result in results[:3]:  # Use first 3 results
                title = result.get('title', '')
                snippet = result.get('snippet', '')
                
                if title and snippet:
                    # Extract potential facts (simple heuristic)
                    if any(word in snippet.lower() for word in ['è', 'sono', 'ha', 'hanno', 'può', 'possono']):
                        fact = f"{title}: {snippet[:100]}..."
                        facts.append(fact)
            
            return facts[:5]  # Return max 5 facts
            
        except Exception:
            return []
    
    def _extract_related_topics(self, results: List[Dict[str, str]], query: str) -> List[str]:
        """Extract related topics from search results."""
        try:
            topics = set()
            for result in results:
                title = result.get('title', '')
                # Extract potential related topics from titles
                words = title.lower().split()
                for word in words:
                    if len(word) > 4 and word not in query.lower():
                        topics.add(word.title())
            
            return list(topics)[:10]  # Return max 10 topics
            
        except Exception:
            return []
    
    def get_current_info(self, topic: str) -> str:
        """
        Get current information about a topic using web search.
        
        Args:
            topic: Topic to search for
            
        Returns:
            Formatted information about the topic
        """
        results = self.web_search(topic, max_results=3)
        
        if not results or "error" in results[0]:
            return f"Could not find current information about {topic}"
        
        info = f"Current information about {topic}:\n\n"
        for i, result in enumerate(results, 1):
            info += f"{i}. {result['title']}\n"
            info += f"   {result['snippet']}\n"
            info += f"   Source: {result['url']}\n\n"
        
        return info
    
    def create_database_schema(self, db_type: str, table_name: str, fields: List[Dict[str, str]]) -> str:
        """
        Create database schema for various database types.
        
        Args:
            db_type: Type of database (mysql, postgresql, sqlite, mongodb)
            table_name: Name of the table/collection
            fields: List of field definitions
            
        Returns:
            SQL or schema code
        """
        try:
            if db_type.lower() == 'sqlite':
                return self._create_sqlite_schema(table_name, fields)
            elif db_type.lower() in ['mysql', 'mariadb']:
                return self._create_mysql_schema(table_name, fields)
            elif db_type.lower() == 'postgresql':
                return self._create_postgresql_schema(table_name, fields)
            elif db_type.lower() == 'mongodb':
                return self._create_mongodb_schema(table_name, fields)
            else:
                return f"Database type '{db_type}' not supported. Supported types: sqlite, mysql, postgresql, mongodb"
                
        except Exception as e:
            return f"Error creating database schema: {str(e)}"
    
    def _create_sqlite_schema(self, table_name: str, fields: List[Dict[str, str]]) -> str:
        """Create SQLite schema."""
        sql = f"CREATE TABLE {table_name} (\n"
        sql += "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        
        for field in fields:
            field_name = field.get('name', 'field')
            field_type = field.get('type', 'TEXT')
            nullable = field.get('nullable', True)
            unique = field.get('unique', False)
            
            sql += f"    {field_name} {field_type}"
            if not nullable:
                sql += " NOT NULL"
            if unique:
                sql += " UNIQUE"
            sql += ",\n"
        
        sql = sql.rstrip(",\n") + "\n);"
        return sql
    
    def _create_mysql_schema(self, table_name: str, fields: List[Dict[str, str]]) -> str:
        """Create MySQL schema."""
        sql = f"CREATE TABLE {table_name} (\n"
        sql += "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        
        for field in fields:
            field_name = field.get('name', 'field')
            field_type = field.get('type', 'VARCHAR(255)')
            nullable = field.get('nullable', True)
            unique = field.get('unique', False)
            
            sql += f"    {field_name} {field_type}"
            if not nullable:
                sql += " NOT NULL"
            if unique:
                sql += " UNIQUE"
            sql += ",\n"
        
        sql = sql.rstrip(",\n") + "\n);"
        return sql
    
    def _create_postgresql_schema(self, table_name: str, fields: List[Dict[str, str]]) -> str:
        """Create PostgreSQL schema."""
        sql = f"CREATE TABLE {table_name} (\n"
        sql += "    id SERIAL PRIMARY KEY,\n"
        
        for field in fields:
            field_name = field.get('name', 'field')
            field_type = field.get('type', 'VARCHAR(255)')
            nullable = field.get('nullable', True)
            unique = field.get('unique', False)
            
            sql += f"    {field_name} {field_type}"
            if not nullable:
                sql += " NOT NULL"
            if unique:
                sql += " UNIQUE"
            sql += ",\n"
        
        sql = sql.rstrip(",\n") + "\n);"
        return sql
    
    def _create_mongodb_schema(self, table_name: str, fields: List[Dict[str, str]]) -> str:
        """Create MongoDB schema."""
        schema = f"// MongoDB Collection: {table_name}\n"
        schema += "// Document Schema:\n{\n"
        schema += "    _id: ObjectId(),\n"
        
        for field in fields:
            field_name = field.get('name', 'field')
            field_type = field.get('type', 'String')
            nullable = field.get('nullable', True)
            
            schema += f"    {field_name}: {field_type}"
            if not nullable:
                schema += " // Required"
            schema += ",\n"
        
        schema += "}\n\n"
        schema += "// Example document:\n"
        schema += "{\n"
        schema += "    _id: ObjectId('507f1f77bcf86cd799439011'),\n"
        
        for field in fields:
            field_name = field.get('name', 'field')
            field_type = field.get('type', 'String')
            
            if field_type.lower() in ['string', 'varchar', 'text']:
                schema += f"    {field_name}: \"example_value\",\n"
            elif field_type.lower() in ['int', 'integer', 'number']:
                schema += f"    {field_name}: 123,\n"
            elif field_type.lower() in ['bool', 'boolean']:
                schema += f"    {field_name}: true,\n"
            else:
                schema += f"    {field_name}: null,\n"
        
        schema += "}"
        return schema
    
    def generate_code(self, language: str, description: str, complexity: str = "medium") -> str:
        """
        Generate code based on description and language.
        
        Args:
            language: Programming language
            description: What the code should do
            complexity: simple, medium, complex
            
        Returns:
            Generated code
        """
        try:
            if language.lower() == 'python':
                return self._generate_python_code(description, complexity)
            elif language.lower() == 'javascript':
                return self._generate_javascript_code(description, complexity)
            elif language.lower() == 'java':
                return self._generate_java_code(description, complexity)
            elif language.lower() == 'sql':
                return self._generate_sql_code(description, complexity)
            else:
                return f"Language '{language}' not supported. Supported languages: python, javascript, java, sql"
                
        except Exception as e:
            return f"Error generating code: {str(e)}"
    
    def _generate_python_code(self, description: str, complexity: str) -> str:
        """Generate Python code."""
        if "database" in description.lower() or "db" in description.lower():
            return self._generate_python_database_code(description)
        elif "web" in description.lower() or "flask" in description.lower() or "django" in description.lower():
            return self._generate_python_web_code(description)
        elif "api" in description.lower() or "rest" in description.lower():
            return self._generate_python_api_code(description)
        else:
            return self._generate_python_general_code(description, complexity)
    
    def _generate_python_database_code(self, description: str) -> str:
        """Generate Python database code."""
        return f'''#!/usr/bin/env python3
"""
Database Management Code
Generated by Angelo AI Assistant
Description: {description}
"""

import sqlite3
import json
from typing import List, Dict, Any

class DatabaseManager:
    def __init__(self, db_path: str = "database.db"):
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        """Connect to database."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
    
    def disconnect(self):
        """Disconnect from database."""
        if self.connection:
            self.connection.close()
    
    def create_table(self, table_name: str, columns: Dict[str, str]):
        """Create a table with specified columns."""
        columns_sql = ", ".join([f"{{col}} {{type}}" for col, type in columns.items()])
        sql = f"CREATE TABLE IF NOT EXISTS {{table_name}} ({{columns_sql}})"
        
        cursor = self.connection.cursor()
        cursor.execute(sql)
        self.connection.commit()
    
    def insert_data(self, table_name: str, data: Dict[str, Any]):
        """Insert data into table."""
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?" for _ in data.values()])
        sql = f"INSERT INTO {{table_name}} ({{columns}}) VALUES ({{placeholders}})"
        
        cursor = self.connection.cursor()
        cursor.execute(sql, list(data.values()))
        self.connection.commit()
        return cursor.lastrowid
    
    def select_data(self, table_name: str, where_clause: str = None) -> List[Dict[str, Any]]:
        """Select data from table."""
        sql = f"SELECT * FROM {{table_name}}"
        if where_clause:
            sql += f" WHERE {{where_clause}}"
        
        cursor = self.connection.cursor()
        cursor.execute(sql)
        return [dict(row) for row in cursor.fetchall()]
    
    def update_data(self, table_name: str, data: Dict[str, Any], where_clause: str):
        """Update data in table."""
        set_clause = ", ".join([f"{{col}} = ?" for col in data.keys()])
        sql = f"UPDATE {{table_name}} SET {{set_clause}} WHERE {{where_clause}}"
        
        cursor = self.connection.cursor()
        cursor.execute(sql, list(data.values()))
        self.connection.commit()
        return cursor.rowcount
    
    def delete_data(self, table_name: str, where_clause: str):
        """Delete data from table."""
        sql = f"DELETE FROM {{table_name}} WHERE {{where_clause}}"
        
        cursor = self.connection.cursor()
        cursor.execute(sql)
        self.connection.commit()
        return cursor.rowcount

# Example usage
if __name__ == "__main__":
    db = DatabaseManager()
    db.connect()
    
    # Create a sample table
    db.create_table("users", {
        "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
        "name": "TEXT NOT NULL",
        "email": "TEXT UNIQUE",
        "created_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
    })
    
    # Insert sample data
    db.insert_data("users", {
        "name": "John Doe",
        "email": "john@example.com"
    })
    
    # Select data
    users = db.select_data("users")
    print("Users:", json.dumps(users, indent=2))
    
    db.disconnect()
'''
    
    def _generate_python_web_code(self, description: str) -> str:
        """Generate Python web code."""
        return f'''#!/usr/bin/env python3
"""
Web Application Code
Generated by Angelo AI Assistant
Description: {description}
"""

from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

@app.route('/')
def home():
    """Home page."""
    return render_template('index.html')

@app.route('/api/data', methods=['GET'])
def get_data():
    """API endpoint to get data."""
    data = {{"message": "Hello from Flask API!", "status": "success"}}
    return jsonify(data)

@app.route('/api/data', methods=['POST'])
def post_data():
    """API endpoint to post data."""
    data = request.get_json()
    # Process data here
    return jsonify({{"message": "Data received", "data": data}})

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get users endpoint."""
    users = [
        {{"id": 1, "name": "John Doe", "email": "john@example.com"}},
        {{"id": 2, "name": "Jane Smith", "email": "jane@example.com"}}
    ]
    return jsonify(users)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
'''
    
    def _generate_python_api_code(self, description: str) -> str:
        """Generate Python API code."""
        return f'''#!/usr/bin/env python3
"""
REST API Code
Generated by Angelo AI Assistant
Description: {description}
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# Sample data storage (in production, use a database)
data_store = {{}}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({{"status": "healthy", "message": "API is running"}})

@app.route('/api/items', methods=['GET'])
def get_items():
    """Get all items."""
    return jsonify({{"items": list(data_store.values())}})

@app.route('/api/items/<item_id>', methods=['GET'])
def get_item(item_id):
    """Get specific item."""
    if item_id in data_store:
        return jsonify(data_store[item_id])
    return jsonify({{"error": "Item not found"}}), 404

@app.route('/api/items', methods=['POST'])
def create_item():
    """Create new item."""
    data = request.get_json()
    item_id = str(len(data_store) + 1)
    data['id'] = item_id
    data_store[item_id] = data
    return jsonify({{"message": "Item created", "item": data}}), 201

@app.route('/api/items/<item_id>', methods=['PUT'])
def update_item(item_id):
    """Update item."""
    if item_id not in data_store:
        return jsonify({{"error": "Item not found"}}), 404
    
    data = request.get_json()
    data['id'] = item_id
    data_store[item_id] = data
    return jsonify({{"message": "Item updated", "item": data}})

@app.route('/api/items/<item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete item."""
    if item_id not in data_store:
        return jsonify({{"error": "Item not found"}}), 404
    
    del data_store[item_id]
    return jsonify({{"message": "Item deleted"}})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
'''
    
    def _generate_python_general_code(self, description: str, complexity: str) -> str:
        """Generate general Python code."""
        return f'''#!/usr/bin/env python3
"""
Python Code
Generated by Angelo AI Assistant
Description: {description}
Complexity: {complexity}
"""

import os
import sys
import json
from typing import List, Dict, Any

def main():
    """Main function."""
    print("Hello from Python!")
    print(f"Description: {description}")
    
    # Add your code here based on the description
    if "file" in description.lower():
        handle_file_operations()
    elif "data" in description.lower():
        handle_data_processing()
    elif "web" in description.lower():
        handle_web_operations()
    else:
        print("General functionality implemented")

def handle_file_operations():
    """Handle file operations."""
    print("File operations functionality")

def handle_data_processing():
    """Handle data processing."""
    print("Data processing functionality")

def handle_web_operations():
    """Handle web operations."""
    print("Web operations functionality")

if __name__ == "__main__":
    main()
'''
    
    def _generate_javascript_code(self, description: str, complexity: str) -> str:
        """Generate JavaScript code."""
        return f'''// JavaScript Code
// Generated by Angelo AI Assistant
// Description: {description}
// Complexity: {complexity}

class {description.replace(' ', '').title()} {{
    constructor() {{
        this.initialized = true;
        console.log('{description} initialized');
    }}
    
    // Add your methods here
    process() {{
        console.log('Processing...');
        return this;
    }}
    
    // Example method
    example() {{
        return {{
            message: 'Hello from JavaScript!',
            description: '{description}'
        }};
    }}
}}

// Usage
const instance = new {description.replace(' ', '').title()}();
console.log(instance.example());
'''
    
    def _generate_java_code(self, description: str, complexity: str) -> str:
        """Generate Java code."""
        class_name = description.replace(' ', '').title()
        return f'''// Java Code
// Generated by Angelo AI Assistant
// Description: {description}
// Complexity: {complexity}

public class {class_name} {{
    private boolean initialized;
    
    public {class_name}() {{
        this.initialized = true;
        System.out.println("{description} initialized");
    }}
    
    // Add your methods here
    public void process() {{
        System.out.println("Processing...");
    }}
    
    // Example method
    public String example() {{
        return "Hello from Java! Description: {description}";
    }}
    
    public static void main(String[] args) {{
        {class_name} instance = new {class_name}();
        System.out.println(instance.example());
    }}
}}
'''
    
    def _generate_sql_code(self, description: str, complexity: str) -> str:
        """Generate SQL code."""
        return f'''-- SQL Code
-- Generated by Angelo AI Assistant
-- Description: {description}
-- Complexity: {complexity}

-- Create table
CREATE TABLE IF NOT EXISTS example_table (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO example_table (name, description) VALUES 
    ('Example 1', 'First example record'),
    ('Example 2', 'Second example record');

-- Select data
SELECT * FROM example_table WHERE name LIKE '%example%';

-- Update data
UPDATE example_table 
SET description = 'Updated description' 
WHERE id = 1;

-- Delete data
DELETE FROM example_table WHERE id = 2;
'''
