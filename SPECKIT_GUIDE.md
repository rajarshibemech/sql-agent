# SpecKit Code Generation Guide for SQL Agent

This guide provides a detailed walkthrough of using SpecKit to generate code for the SQL Agent project, including API services, database models, and component specifications.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Structure](#project-structure)
3. [Specification File Format](#specification-file-format)
4. [Code Generation Workflow](#code-generation-workflow)
5. [SQL Agent Specific Examples](#sql-agent-specific-examples)
6. [Template Configuration](#template-configuration)
7. [Advanced Usage](#advanced-usage)
8. [Troubleshooting](#troubleshooting)

---

## Quick Start

### 1. Prerequisites

Ensure you have SpecKit installed in your project:

```bash
# Install SpecKit globally
npm install -g @speckit/cli

# Or as a dev dependency
npm install --save-dev @speckit/cli

# Verify installation
speckit --version
```

### 2. Initialize SpecKit (if not already initialized)

```bash
# From project root
speckit init

# This creates:
# - .specify/ directory
# - .specify/config.yaml
# - .specify/templates/ directory
# - .specify/scripts/ directory
```

### 3. Create Your First Spec

```bash
# Create specs directory
mkdir -p specs/services

# Create a service specification
cat > specs/services/user.service.spec.yaml << 'EOF'
name: UserService
type: service
description: User management API service
methods:
  - name: getUser
    params:
      - name: id
        type: string
    returns: User
  - name: createUser
    params:
      - name: userData
        type: CreateUserInput
    returns: User
EOF
```

### 4. Generate Code

```bash
# Generate from all specs
npm run generate

# Or generate from specific spec
speckit generate --spec specs/services/user.service.spec.yaml

# Watch mode for development
speckit watch
```

---

## Project Structure

```
sql-agent/
├── backend/
│   ├── src/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── utils/
│   ├── specs/                    # Specification files
│   │   ├── models/              # Data model specs
│   │   ├── services/            # Service class specs
│   │   ├── api/                 # API endpoint specs
│   │   └── hooks/               # Backend hook specs
│   └── .specify/                # SpecKit configuration
│       ├── templates/
│       │   ├── service.hbs
│       │   ├── model.hbs
│       │   ├── api-endpoint.hbs
│       │   └── types.hbs
│       ├── scripts/
│       └── config.yaml
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── hooks/
│   ├── specs/                    # Frontend specs
│   │   ├── components/
│   │   └── hooks/
│   └── .specify/
│       ├── templates/
│       │   ├── component.hbs
│       │   ├── hook.hbs
│       │   └── styles.hbs
│       └── config.yaml
│
└── specs/                        # Shared specs
    └── models/                   # Shared data models
```

---

## Specification File Format

### Basic Spec Structure

```yaml
# specs/services/agent.service.spec.yaml
name: SQLAgentService
type: service
description: "Core SQL Agent service for natural language query processing"

# Optional: dependencies on other specs
imports:
  - path: "specs/models/query.model.spec.yaml"
    alias: QueryModel

# Service methods
methods:
  - name: queryDatabase
    description: "Execute natural language query against database"
    params:
      - name: question
        type: string
        description: "Natural language question"
      - name: context
        type: QueryContext
        optional: true
    returns: QueryResult
    throws:
      - QueryExecutionError
      - ValidationError

  - name: analyzeResults
    description: "Analyze query results for visualization"
    params:
      - name: data
        type: any[]
      - name: query
        type: string
    returns: VisualizationRecommendation

# Optional: configuration
config:
  timeout: 30000
  maxRetries: 3
  logLevel: debug
```

### Model Specification

```yaml
# specs/models/query.model.spec.yaml
name: QueryRequest
type: model
description: "Request model for SQL agent queries"

fields:
  - name: query
    type: string
    required: true
    description: "Natural language query"

  - name: context
    type: ChatContext[]
    required: false
    description: "Previous conversation context"

  - name: timeout
    type: number
    required: false
    default: 30000
    description: "Query timeout in milliseconds"

exports:
  - name: QueryRequest
    type: interface
```

### API Endpoint Specification

```yaml
# specs/api/query.endpoint.spec.yaml
name: QueryEndpoint
type: api-endpoint
method: POST
path: /api/query
description: "Main SQL agent query endpoint"

request:
  model: QueryRequest
  contentType: application/json

response:
  model: QueryResponse
  statusCode: 200

error_responses:
  - statusCode: 400
    model: ErrorResponse
  - statusCode: 500
    model: ErrorResponse

middleware:
  - sanitize_input
  - detect_prompt_injection
  - rate_limit
```

### React Component Specification

```yaml
# specs/components/chat-interface.component.spec.yaml
name: ChatInterface
type: react-component
description: "Main chat interface for SQL Agent"

props:
  - name: onQuery
    type: (query: string) => Promise<QueryResponse>
    required: true
    description: "Callback when user submits a query"

  - name: examples
    type: ExampleQuery[]
    required: false
    description: "Example queries to display"

  - name: theme
    type: 'light' | 'dark'
    default: light

state:
  - name: messages
    type: Message[]
    initial: "[]"

  - name: loading
    type: boolean
    initial: "false"

effects:
  - name: initialize
    description: "Load examples on mount"
    dependencies: []

hooks:
  - name: useQuery
    path: "@/hooks/useQuery"
```

### React Hook Specification

```yaml
# specs/hooks/useQuery.hook.spec.yaml
name: useQuery
type: react-hook
description: "Hook for executing SQL agent queries"

generic: T

parameters:
  - name: options
    type: QueryOptions
    optional: true

returns:
  - name: data
    type: T | null
  - name: loading
    type: boolean
  - name: error
    type: Error | null
  - name: execute
    type: (query: string) => Promise<T>
```

---

## Code Generation Workflow

### Step 1: Define Specifications

Create YAML files describing the code you want to generate:

```bash
# Create model spec
cat > specs/models/visualization.model.spec.yaml << 'EOF'
name: VisualizationConfig
type: model
description: "Configuration for data visualization"

fields:
  - name: type
    type: enum
    values: [bar, line, pie, table]
    required: true
  
  - name: title
    type: string
    required: true
  
  - name: xLabel
    type: string
    required: false
  
  - name: yLabel
    type: string
    required: false
EOF

# Create service spec
cat > specs/services/visualization.service.spec.yaml << 'EOF'
name: VisualizationService
type: service
description: "Service for analyzing query results and recommending visualizations"

methods:
  - name: analyzeData
    params:
      - name: data
        type: any[]
      - name: query
        type: string
    returns: VisualizationRecommendation

  - name: getChartConfig
    params:
      - name: data
        type: any[]
      - name: type
        type: string
    returns: VisualizationConfig
EOF
```

### Step 2: Create/Update Templates

Templates in `.specify/templates/` define how specs become code:

#### Service Template (`.specify/templates/service.hbs`)

```handlebars
{{! Backend service template }}
"""{{name}} - Auto-generated from spec"""

import logging
from typing import {{#each imports}}{{this}}{{#unless @last}}, {{/unless}}{{/each}}

logger = logging.getLogger(__name__)

{{#if description}}
{{! Docstring }}
"""{{description}}"""
{{/if}}

class {{name}}:
    """{{description}}"""

    def __init__(self):
        """Initialize {{name}}"""
        logger.debug("Initializing {{name}}")

{{#each methods}}
    def {{name}}(self{{#each params}}, {{name}}: {{type}}{{/each}}){{#if returns}} -> {{returns}}{{/if}}:
        """{{description}}
        
{{#each params}}
        Args:
            {{name}}: {{description}}
{{/each}}
{{#if returns}}
        Returns:
            {{returns}}: {{returnDescription}}
{{/if}}
        """
        # TODO: Implement {{name}}
        raise NotImplementedError(f"{{name}} not yet implemented")

{{/each}}
```

#### Component Template (`.specify/templates/react-component.hbs`)

```handlebars
{{! React component template }}
'use client';

import React{{#if hasHooks}}, { useState, useEffect }{{/if}} from 'react';
{{#each imports}}
import {{this}};
{{/each}}

{{#if description}}
/**
 * {{description}}
 */
{{/if}}
interface {{name}}Props {
{{#each props}}
  {{name}}: {{type}};
{{/each}}
}

export const {{name}}: React.FC<{{name}}Props> = ({
{{#each props}}
  {{name}},
{{/each}}
}) => {
{{#each state}}
  const [{{name}}, set{{capitalize name}}] = useState({{initial}});
{{/each}}

{{#each effects}}
  useEffect(() => {
    // {{description}}
    // TODO: Implement effect
  }, [{{dependencies}}]);
{{/each}}

  return (
    <div className="{{kebab-case name}}">
      {/* Component content */}
    </div>
  );
};

export default {{name}};
```

#### Model/Types Template (`.specify/templates/types.hbs`)

```handlebars
{{! TypeScript types template }}
{{#if description}}
/**
 * {{description}}
 */
{{/if}}
export interface {{name}} {
{{#each fields}}
  {{! Field with optional marker }}
  {{name}}{{#unless required}}?{{/unless}}: {{type}};
{{/each}}
}

{{#if enums}}
{{#each enums}}
export enum {{name}} {
{{#each values}}
  {{this}} = '{{this}}',
{{/each}}
}
{{/each}}
{{/if}}
```

### Step 3: Configure SpecKit

Create `.specify/config.yaml`:

```yaml
# .specify/config.yaml
version: 1.0

# Input configuration
input:
  specs:
    - path: "specs/**/*.spec.yaml"
      pattern: "**/*.spec.{yaml,json}"

# Output configuration
output:
  backend:
    models: "backend/src/models"
    services: "backend/src/services"
    api: "backend/src/api"
    types: "backend/src/types"
  
  frontend:
    components: "frontend/src/components"
    hooks: "frontend/src/hooks"
    types: "frontend/src/types"

# Template configuration
templates:
  backend:
    service: ".specify/templates/service.hbs"
    model: ".specify/templates/model.hbs"
    api-endpoint: ".specify/templates/api-endpoint.hbs"
    types: ".specify/templates/types.hbs"
  
  frontend:
    component: ".specify/templates/react-component.hbs"
    hook: ".specify/templates/react-hook.hbs"
    types: ".specify/templates/types.hbs"

# Generation options
generation:
  overwrite: false
  createIndexFiles: true
  formatOutput: true
  typescript: true

# Hooks
hooks:
  pre:
    - "npm run lint:specs"
  post:
    - "npm run format:generated"
    - "npm run type-check"
```

### Step 4: Run Generation

```bash
# Generate all specs
npm run generate

# Generate specific spec
speckit generate --spec specs/services/query.service.spec.yaml

# Dry run (preview without writing)
speckit generate --dry-run

# Watch mode for development
npm run generate:watch

# Generate with verbose output
speckit generate --verbose
```

### Step 5: Review and Integrate Generated Code

```bash
# Check generated files
git status

# Review generated code
code src/services/QueryService.ts

# Run tests to verify
npm test

# Commit generated code or regenerate as needed
git add src/
git commit -m "chore: regenerate code from specs"
```

---

## SQL Agent Specific Examples

### Example 1: Generate Query Service

**Specification** (`specs/services/query.service.spec.yaml`):

```yaml
name: SQLQueryService
type: service
description: "Service for executing SQL queries with LLM assistance"

methods:
  - name: executeQuery
    description: "Execute a natural language query"
    params:
      - name: question
        type: string
        description: "Natural language question"
      - name: maxRetries
        type: number
        default: 3
    returns: QueryResult
    throws:
      - DatabaseError
      - ValidationError

  - name: analyzeResults
    description: "Analyze results for visualization recommendation"
    params:
      - name: data
        type: any[]
      - name: sqlQuery
        type: string
    returns: VisualizationRecommendation

  - name: explainQuery
    description: "Generate explanation for SQL query"
    params:
      - name: sqlQuery
        type: string
    returns: string
```

**Generate Command**:
```bash
speckit generate --spec specs/services/query.service.spec.yaml
```

**Generated Output** (`backend/src/services/SQLQueryService.ts`):

```python
"""SQLQueryService - Auto-generated from spec"""

import logging
from typing import Any, List, Dict

logger = logging.getLogger(__name__)

class SQLQueryService:
    """Service for executing SQL queries with LLM assistance"""

    def __init__(self):
        """Initialize SQLQueryService"""
        logger.debug("Initializing SQLQueryService")

    def execute_query(self, question: str, max_retries: int = 3) -> QueryResult:
        """Execute a natural language query
        
        Args:
            question: Natural language question
            max_retries: Number of retries (default: 3)
        
        Returns:
            QueryResult: Query execution result
        
        Raises:
            DatabaseError: If database operation fails
            ValidationError: If input validation fails
        """
        # TODO: Implement execute_query
        raise NotImplementedError("execute_query not yet implemented")

    def analyze_results(self, data: List[Any], sql_query: str) -> VisualizationRecommendation:
        """Analyze results for visualization recommendation
        
        Args:
            data: Query result data
            sql_query: The executed SQL query
        
        Returns:
            VisualizationRecommendation: Recommended visualization configuration
        """
        # TODO: Implement analyze_results
        raise NotImplementedError("analyze_results not yet implemented")

    def explain_query(self, sql_query: str) -> str:
        """Generate explanation for SQL query
        
        Args:
            sql_query: SQL query to explain
        
        Returns:
            str: Human-readable explanation
        """
        # TODO: Implement explain_query
        raise NotImplementedError("explain_query not yet implemented")
```

### Example 2: Generate React Chat Component

**Specification** (`specs/components/query-chat.component.spec.yaml`):

```yaml
name: QueryChat
type: react-component
description: "Chat interface for SQL Agent queries"

props:
  - name: apiUrl
    type: string
    required: true
  
  - name: examples
    type: ExampleQuery[]
    required: false

state:
  - name: messages
    type: ChatMessage[]
    initial: "[]"
  
  - name: isLoading
    type: boolean
    initial: "false"
  
  - name: error
    type: string | null
    initial: "null"

effects:
  - name: loadExamples
    description: "Load example queries on component mount"
    dependencies: []

hooks:
  - name: useQueryApi
    path: "@/hooks/useQueryApi"
```

**Generated Output** (`frontend/src/components/QueryChat.tsx`):

```typescript
'use client';

import React, { useState, useEffect } from 'react';
import { ChatMessage, ExampleQuery } from '@/types';
import { useQueryApi } from '@/hooks/useQueryApi';

/**
 * Chat interface for SQL Agent queries
 */
interface QueryChatProps {
  apiUrl: string;
  examples?: ExampleQuery[];
}

export const QueryChat: React.FC<QueryChatProps> = ({
  apiUrl,
  examples,
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Load example queries on component mount
    // TODO: Implement effect
  }, []);

  return (
    <div className="query-chat">
      {/* Component content */}
    </div>
  );
};

export default QueryChat;
```

### Example 3: Generate API Response Types

**Specification** (`specs/models/query-response.model.spec.yaml`):

```yaml
name: QueryResponse
type: model
description: "Response model for query execution"

fields:
  - name: status
    type: enum
    values: [success, error, warning]
    required: true
  
  - name: answer
    type: string
    required: true
    description: "Natural language answer"
  
  - name: sql_query
    type: string
    required: false
    description: "Generated SQL query"
  
  - name: result_data
    type: any[]
    required: false
    description: "Query result data"
  
  - name: visualization
    type: VisualizationConfig
    required: false
    description: "Visualization recommendation"
  
  - name: error
    type: ErrorDetail
    required: false
    description: "Error details if status is error"

  - name: execution_time_ms
    type: number
    required: false
    description: "Query execution time in milliseconds"
```

**Generated Output** (`backend/src/models/query_response.py`):

```python
"""QueryResponse - Auto-generated from spec"""

from typing import Optional, Any, List
from enum import Enum
from dataclasses import dataclass

class StatusEnum(str, Enum):
    """Status enum"""
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"

@dataclass
class QueryResponse:
    """Response model for query execution"""
    
    status: StatusEnum
    answer: str
    sql_query: Optional[str] = None
    result_data: Optional[List[Any]] = None
    visualization: Optional['VisualizationConfig'] = None
    error: Optional['ErrorDetail'] = None
    execution_time_ms: Optional[float] = None
```

---

## Template Configuration

### Template Directory Structure

```
.specify/templates/
├── README.md                    # Template documentation
├── shared/
│   ├── header.hbs              # File headers
│   ├── imports.hbs             # Import statements
│   └── exports.hbs             # Export statements
├── backend/
│   ├── service.hbs             # Service class template
│   ├── model.hbs               # Model/dataclass template
│   ├── api-endpoint.hbs        # API route template
│   ├── types.hbs               # Type definitions
│   └── decorators.hbs          # Decorator templates
├── frontend/
│   ├── react-component.hbs     # React component template
│   ├── react-hook.hbs          # Custom hook template
│   ├── styles.module.css       # CSS module template
│   └── types.hbs               # TypeScript types
└── database/
    ├── migration.hbs           # Database migration template
    └── schema.hbs              # Schema definition template
```

### Custom Helper Functions

Add custom Handlebars helpers in `.specify/config.yaml`:

```yaml
helpers:
  - name: kebabCase
    function: (str) => str.replace(/([a-z])([A-Z])/g, '$1-$2').toLowerCase()
  
  - name: snakeCase
    function: (str) => str.replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase()
  
  - name: pascalCase
    function: (str) => str.replace(/(?:^\w|[A-Z]|\b\w)/g, word => word.toUpperCase())
  
  - name: camelCase
    function: (str) => str.charAt(0).toLowerCase() + str.slice(1)
```

---

## Advanced Usage

### Conditional Generation

```yaml
# specs/user.service.spec.yaml
name: UserService
type: service
platforms: [backend, frontend]  # Generate for both

features:
  auth: true
  validation: true
  logging: true
```

### Spec Inheritance

```yaml
# specs/services/base.service.spec.yaml
name: BaseService
type: service
abstract: true

methods:
  - name: log
    params:
      - name: message
        type: string

---

# specs/services/user.service.spec.yaml
name: UserService
type: service
extends: BaseService

methods:
  - name: getUser
    params:
      - name: id
        type: string
```

### Multiple Output Formats

```yaml
# .specify/config.yaml
output:
  formats:
    - typescript
    - python
    - openapi
    - graphql

  typescript:
    path: "frontend/src/types"
    format: "export interface"
  
  python:
    path: "backend/src/models"
    format: "@dataclass"
```

### Integration with Git Hooks

```yaml
# .specify/config.yaml
hooks:
  pre-generate:
    - "npm run lint:specs"
    - "npm run validate:specs"
  
  post-generate:
    - "npm run format"
    - "npm run type-check"
    - "npm run test"
```

---

## Troubleshooting

### Issue: Template Variables Not Rendering

**Problem**: `{{variableName}}` appears in generated code

**Solution**:
1. Check spec file has the variable defined
2. Verify YAML syntax (indentation, colons)
3. Use correct case matching between spec and template
4. Test template: `speckit validate --template template.hbs`

```bash
# Debug specific spec
speckit generate --spec specs/services/user.service.spec.yaml --verbose
```

### Issue: Generated Files Have Wrong Paths

**Problem**: Files generated in wrong directory

**Solution**:
1. Check `output` configuration in `.specify/config.yaml`
2. Verify template includes correct path logic
3. Ensure directory exists or use `createIndexFiles: true`

```yaml
# .specify/config.yaml
output:
  backend:
    services: "backend/src/services"  # Make sure this path is correct
```

### Issue: Spec Validation Errors

**Problem**: "Invalid spec format"

**Solution**:
1. Validate YAML syntax (use online YAML validator)
2. Check required fields are present
3. Verify field types match allowed values

```bash
# Validate all specs
speckit validate

# Validate specific spec
speckit validate --spec specs/services/user.service.spec.yaml
```

### Issue: TypeScript Compilation Errors

**Problem**: Generated code doesn't compile

**Solution**:
1. Check template generates valid TypeScript
2. Verify imports are correct
3. Check type definitions match

```bash
# Type-check generated files
npm run type-check

# Fix errors
npm run format:generated
```

### Issue: Circular Dependencies in Specs

**Problem**: Specs reference each other

**Solution**:
1. Check `imports` in specs
2. Use abstract base specs
3. Separate concerns into smaller specs

```yaml
# specs/models/base.model.spec.yaml
name: BaseModel
type: model
abstract: true

# specs/models/user.model.spec.yaml
name: User
type: model
extends: BaseModel
```

---

## Best Practices for SQL Agent

### 1. Organize Specs by Domain

```
specs/
├── agent/
│   └── query.service.spec.yaml
├── visualization/
│   └── recommendation.model.spec.yaml
├── database/
│   └── connection.service.spec.yaml
└── api/
    ├── query.endpoint.spec.yaml
    └── health.endpoint.spec.yaml
```

### 2. Keep Specs DRY

Use shared models and base services:

```yaml
# specs/models/shared.model.spec.yaml
name: ApiResponse
type: model
generic: T
abstract: true

# specs/models/query-response.model.spec.yaml
name: QueryResponse
type: model
extends: ApiResponse
```

### 3. Document Specifications

```yaml
name: QueryService
type: service
description: |
  Executes natural language queries against the database.
  
  Features:
  - SQL generation from natural language
  - Result analysis and visualization
  - Query caching
  
  Example:
    service = QueryService()
    result = service.execute_query("Top 10 customers by revenue")
    
  @author Rajarshi Guha
  @since 1.0.0
  @see {path: specs/models/query-response.model.spec.yaml}
```

### 4. Version Your Specs

```yaml
# specs/services/query.service.spec.yaml
name: SQLQueryService
type: service
version: "1.0.0"
changelog:
  - version: 1.0.0
    date: 2026-02-05
    changes:
      - Added executeQuery method
      - Added analyzeResults method
```

### 5. Maintain Backward Compatibility

```yaml
name: QueryService
type: service

deprecated_methods:
  - name: runQuery
    replacedBy: executeQuery
    since: 1.5.0
```

---

## Quick Reference Commands

```bash
# Initialize project
speckit init

# Generate all specs
npm run generate
speckit generate

# Generate specific spec
speckit generate --spec specs/services/query.service.spec.yaml

# Validate specs before generation
speckit validate

# Watch mode (regenerate on changes)
npm run generate:watch
speckit watch

# Dry run (preview without writing)
speckit generate --dry-run

# Verbose output
speckit generate --verbose

# Clean generated files
speckit clean

# Check version
speckit --version

# Help
speckit --help
speckit generate --help
```

---

## Next Steps

1. **Define Specs**: Start by defining specifications for your services and models
2. **Create Templates**: Create Handlebars templates for code generation
3. **Generate Code**: Run `npm run generate` to create code from specs
4. **Review & Test**: Review generated code and run tests
5. **Iterate**: Update specs and regenerate as needed
6. **Automate**: Add generation to CI/CD pipeline

For more information, visit the official SpecKit documentation or check `.specify/` directory.
