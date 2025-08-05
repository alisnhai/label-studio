# Role-Based Access Control (RBAC) Implementation for Label Studio

This document describes the implementation of Role-Based Access Control (RBAC) for Label Studio, providing **Admin**, **Reviewer**, and **Annotator** roles with project-based access control.

## 🎯 Overview

The RBAC system implements a two-level hierarchy:
- **Organization-level roles**: Admin, Reviewer, Annotator
- **Project-level roles**: Manager, Reviewer, Annotator

### Role Hierarchy
```
Organization Admin (Full Control)
├── Organization Reviewer (Review annotations, manage some projects)
├── Organization Annotator (Create annotations)
└── External Users (No access)

Project Manager (Project admin)
├── Project Reviewer (Review annotations in project)
└── Project Annotator (Create annotations in project)
```

## 🚀 Features Implemented

### ✅ Database Schema
- Added `role` field to `OrganizationMember` model
- Added `role` field to `ProjectMember` model with constraints
- Created database migrations for schema changes
- Added data migration for existing users

### ✅ Permission System
- Comprehensive RBAC logic in `core/rbac.py`
- Role-based permission checking functions
- Integration with existing Django permission system
- Organization and project-level access control

### ✅ User Interface Integration
- Helper methods on User model for easy role checking
- Role checking methods on membership models
- Custom Django REST Framework permission classes

### ✅ Management Tools
- `assign_user_role` management command
- `list_user_roles` management command
- Admin interface integration

### ✅ Testing
- Comprehensive test suite in `core/tests/test_rbac.py`
- Tests for all role combinations and permission scenarios

## 📋 Role Definitions

### Organization Roles

#### Admin
**Full system access within the organization**
- Create, view, modify, delete projects
- Manage organization settings
- Invite users and assign roles
- All annotation and task permissions
- Access to all organization data

#### Reviewer  
**Review and quality control focus**
- View and modify projects
- Review, modify, and delete annotations
- Manage labels and project settings
- Cannot delete projects or manage organization

#### Annotator
**Basic annotation tasks**
- View assigned projects
- Create and modify own annotations
- View labels and tasks
- Cannot review others' work or manage projects

### Project Roles

#### Manager
**Project administration**
- Full project management within assigned project
- Create, modify, delete tasks and annotations
- Manage project settings and labels
- Assign tasks to users

#### Reviewer
**Project-level review**
- Review and modify annotations within project
- Quality control for project annotations
- Cannot modify project settings

#### Annotator  
**Project-level annotation**
- Create annotations on assigned tasks
- View and modify own annotations
- Cannot review others' work

## 🛠️ Usage Examples

### Assigning Roles

```bash
# Assign organization admin role
python manage.py assign_user_role --email admin@company.com --role admin --organization 1

# Assign project reviewer role  
python manage.py assign_user_role --email reviewer@company.com --role reviewer --project 5

# Assign project annotator role
python manage.py assign_user_role --email annotator@company.com --role annotator --project 5
```

### Listing User Roles

```bash
# List all roles for a specific user
python manage.py list_user_roles --email user@company.com

# List all users in an organization
python manage.py list_user_roles --organization 1
```

### Programmatic Role Checking

```python
from users.models import User
from projects.models import Project

user = User.objects.get(email='user@example.com')
project = Project.objects.get(id=1)

# Check organization role
org_role = user.get_organization_role()  # Returns: 'admin', 'reviewer', 'annotator', or None

# Check project role
project_role = user.get_project_role(project)  # Returns: 'manager', 'reviewer', 'annotator', or None

# Permission checks
if user.can_access_project(project):
    print("User can access this project")

if user.can_create_annotations(project):
    print("User can create annotations")

if user.can_review_annotations(project):
    print("User can review annotations")

if user.can_manage_project(project):
    print("User can manage project settings")
```

### API Integration

The RBAC system integrates with Django REST Framework:

```python
from core.rbac_permissions import ProjectPermission, AnnotationPermission

# In your API views
class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [ProjectPermission]
    # API will automatically check project-based permissions

class AnnotationViewSet(viewsets.ModelViewSet):
    permission_classes = [AnnotationPermission] 
    # API will check annotation-specific permissions
```

## 🔧 Installation & Setup

### 1. Apply Database Migrations

```bash
cd label_studio
python manage.py migrate organizations
python manage.py migrate projects
```

### 2. Assign Initial Roles

The data migration automatically assigns admin roles to organization creators. For other users:

```bash
# Make existing users admins
python manage.py assign_user_role --email existing_user@company.com --role admin --organization 1

# Or assign appropriate roles based on your needs
python manage.py assign_user_role --email reviewer@company.com --role reviewer --organization 1
```

### 3. Verify Installation

```bash
# Run tests to ensure everything works
python manage.py test core.tests.test_rbac

# List all current user roles
python manage.py list_user_roles
```

## 🔒 Security Considerations

### Permission Inheritance
- Organization-level permissions override project-level permissions
- Organization admins have full access to all projects in their organization
- Project roles only apply within the specific project

### Access Control Rules
1. **Superusers** always have full access
2. **Organization owners** (creators) automatically have admin role
3. **Organization members** need explicit role assignment
4. **Project members** need explicit project membership and role
5. **External users** have no access by default

### API Security
- All API endpoints respect RBAC permissions
- Object-level permissions are checked on every request
- Users can only see and modify resources they have access to

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run RBAC-specific tests
python manage.py test core.tests.test_rbac

# Run with verbose output
python manage.py test core.tests.test_rbac --verbosity=2
```

Tests cover:
- Organization-level permissions for all roles
- Project-level permissions for all roles  
- Permission inheritance scenarios
- Superuser and organization owner special cases
- Helper method functionality
- Edge cases and security scenarios

## 📚 Files Modified/Created

### New Files
- `core/rbac.py` - Core RBAC logic and permission checking
- `core/rbac_permissions.py` - Django REST Framework permission classes
- `core/management/commands/assign_user_role.py` - Role assignment command
- `core/management/commands/list_user_roles.py` - Role listing command
- `core/tests/test_rbac.py` - Comprehensive test suite
- `organizations/migrations/0002_add_role_to_organization_member.py`
- `organizations/migrations/0003_assign_default_roles.py`  
- `projects/migrations/0002_add_role_to_project_member.py`

### Modified Files
- `organizations/models.py` - Added role field and methods to OrganizationMember
- `projects/models.py` - Added role field and methods to ProjectMember
- `projects/mixins.py` - Updated has_permission to use RBAC
- `users/models.py` - Added RBAC helper methods
- `organizations/models.py` - Updated Organization.has_permission

## 🎯 Usage Scenarios

### Small Team (5-10 users)
```bash
# Organization admin manages everything
python manage.py assign_user_role --email admin@team.com --role admin --organization 1

# Everyone else is annotator by default
python manage.py assign_user_role --email user1@team.com --role annotator --organization 1
python manage.py assign_user_role --email user2@team.com --role annotator --organization 1
```

### Large Organization (50+ users)  
```bash
# Department heads as organization admins
python manage.py assign_user_role --email dept_head@company.com --role admin --organization 1

# Project managers as project managers
python manage.py assign_user_role --email pm@company.com --role manager --project 5

# Quality team as reviewers  
python manage.py assign_user_role --email qa@company.com --role reviewer --project 5

# Annotation team as annotators
python manage.py assign_user_role --email annotator@company.com --role annotator --project 5
```

### External Contractors
```bash
# Add contractors to specific projects only
python manage.py assign_user_role --email contractor@external.com --role annotator --project 10
# They won't have organization-level access
```

## 🔄 Migration Path from Existing Label Studio

1. **Backup your database** before applying migrations
2. Apply the RBAC migrations
3. Existing organization owners will automatically become admins
4. All other users will default to 'annotator' role
5. Review and reassign roles as needed using management commands
6. Test permissions thoroughly before going to production

## 🆘 Troubleshooting

### Common Issues

**Users can't access projects they used to access**
```bash
# Check current user roles
python manage.py list_user_roles --email user@example.com

# Assign appropriate role
python manage.py assign_user_role --email user@example.com --role reviewer --project 1
```

**API returns 403 Forbidden errors**
- Ensure users have appropriate roles assigned
- Check that API endpoints are using RBAC permission classes
- Verify project membership for project-specific resources

**Testing failures**
```bash
# Run specific test
python manage.py test core.tests.test_rbac.RBACTestCase.test_organization_permissions --verbosity=2
```

### Debug Permission Issues

```python
from core.rbac import user_has_project_permission
from users.models import User
from projects.models import Project

user = User.objects.get(email='problematic_user@example.com')  
project = Project.objects.get(id=1)

# Debug step by step
print(f"User org role: {user.get_organization_role()}")
print(f"User project role: {user.get_project_role(project)}")
print(f"Can access project: {user.can_access_project(project)}")
print(f"Has projects.view permission: {user_has_project_permission(user, project, 'projects.view')}")
```

This RBAC implementation provides a solid foundation for user access management in Label Studio while maintaining the flexibility to extend roles and permissions as needed.