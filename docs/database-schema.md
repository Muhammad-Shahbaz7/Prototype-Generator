# Database Schema & Entity Relationships
AI Requirements-to-Prototype Generator (DigitalSofts Version 1.0)

## Primary Relational Entities

### 1. `users`
- `id` (INTEGER, PK)
- `email` (VARCHAR(255), UNIQUE, NOT NULL)
- `hashed_password` (VARCHAR(255), NOT NULL)
- `full_name` (VARCHAR(255), NULL)
- `role` (ENUM: `admin`, `project_manager`, `developer`)
- `is_active` (BOOLEAN, DEFAULT TRUE)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### 2. `projects`
- `id` (INTEGER, PK)
- `name` (VARCHAR(255), NOT NULL)
- `description` (TEXT)
- `category` (VARCHAR(100))
- `status` (ENUM: `draft`, `analyzing`, `spec_approved`, `prototype_ready`, `completed`)
- `owner_id` (INTEGER, FK -> users.id)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### 3. `requirements`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, UNIQUE, FK -> projects.id)
- `raw_input` (TEXT)
- `problem_statement` (TEXT)
- `target_audience` (TEXT)
- `user_roles_identified` (JSON)
- `functional_requirements` (JSON)
- `non_functional_requirements` (JSON)
- `business_rules` (JSON)
- `system_constraints` (JSON)
- `clarification_questions` (JSON)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### 4. `software_modules`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, FK -> projects.id)
- `name` (VARCHAR(255), NOT NULL)
- `description` (TEXT)
- `key_features` (JSON)
- `inputs` (JSON)
- `outputs` (JSON)
- `permissions` (JSON)
- `dependencies` (JSON)
- `order_index` (INTEGER)

### 5. `user_stories`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, FK -> projects.id)
- `module_name` (VARCHAR(255))
- `title` (VARCHAR(255), NOT NULL)
- `user_role` (VARCHAR(100), NOT NULL)
- `action` (TEXT, NOT NULL)
- `benefit` (TEXT, NOT NULL)
- `acceptance_criteria` (JSON)
- `priority` (VARCHAR(20), `High`, `Medium`, `Low`)
- `status` (VARCHAR(50), DEFAULT `Pending`)

### 6. `database_schemas`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, UNIQUE, FK -> projects.id)
- `schema_name` (VARCHAR(100), DEFAULT `public`)
- `tables_spec` (JSON)
- `mermaid_erd` (TEXT)
- `sql_ddl` (TEXT)
- `updated_at` (TIMESTAMP)

### 7. `prototypes`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, UNIQUE, FK -> projects.id)
- `name` (VARCHAR(255))
- `current_version` (INTEGER, DEFAULT 1)
- `screens_spec` (JSON)
- `theme_config` (JSON)
- `updated_at` (TIMESTAMP)

### 8. `prototype_versions`
- `id` (INTEGER, PK)
- `prototype_id` (INTEGER, FK -> prototypes.id)
- `version_number` (INTEGER, NOT NULL)
- `change_summary` (TEXT)
- `screens_snapshot` (JSON, NOT NULL)
- `created_at` (TIMESTAMP)

### 9. `ai_interaction_history`
- `id` (INTEGER, PK)
- `project_id` (INTEGER, FK -> projects.id)
- `instruction` (TEXT)
- `prompt_type` (VARCHAR(100))
- `model_used` (VARCHAR(100))
- `response_payload` (JSON)
- `status` (VARCHAR(50))
- `created_at` (TIMESTAMP)
