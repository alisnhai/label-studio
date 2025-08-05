"""
Role-Based Access Control (RBAC) for Label Studio

This module implements role-based permissions for:
- Organization-level roles: Admin, Reviewer, Annotator
- Project-level roles: Manager, Reviewer, Annotator
"""
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from users.models import User
    from projects.models import Project
    from organizations.models import Organization


class RolePermissions:
    """Define what each role can do"""
    
    # Organization-level permissions
    ORG_PERMISSIONS = {
        'admin': {
            'organizations.view', 'organizations.change', 'organizations.delete', 'organizations.invite',
            'projects.create', 'projects.view', 'projects.change', 'projects.delete',
            'tasks.create', 'tasks.view', 'tasks.change', 'tasks.delete',
            'annotations.create', 'annotations.view', 'annotations.change', 'annotations.delete',
            'labels.create', 'labels.view', 'labels.change', 'labels.delete',
            'models.create', 'models.view', 'models.change', 'models.delete',
            'webhooks.view', 'webhooks.change',
            'actions.perform', 'predictions.any', 'avatar.any'
        },
        'reviewer': {
            'projects.view', 'projects.change',
            'tasks.view', 'tasks.change',
            'annotations.view', 'annotations.change', 'annotations.delete',
            'labels.view', 'labels.change',
            'actions.perform'
        },
        'annotator': {
            'projects.view',
            'tasks.view',
            'annotations.create', 'annotations.view', 'annotations.change',
            'labels.view'
        }
    }
    
    # Project-level permissions  
    PROJECT_PERMISSIONS = {
        'manager': {
            'projects.view', 'projects.change',
            'tasks.create', 'tasks.view', 'tasks.change', 'tasks.delete',
            'annotations.create', 'annotations.view', 'annotations.change', 'annotations.delete',
            'labels.create', 'labels.view', 'labels.change', 'labels.delete',
            'actions.perform'
        },
        'reviewer': {
            'projects.view',
            'tasks.view', 'tasks.change',
            'annotations.view', 'annotations.change', 'annotations.delete',
            'labels.view', 'labels.change',
            'actions.perform'
        },
        'annotator': {
            'projects.view',
            'tasks.view',
            'annotations.create', 'annotations.view', 'annotations.change',
            'labels.view'
        }
    }


def get_user_org_role(user: 'User', organization: 'Organization') -> Optional[str]:
    """Get user's role in organization"""
    try:
        from organizations.models import OrganizationMember
        member = OrganizationMember.objects.get(
            user=user, 
            organization=organization,
            deleted_at__isnull=True
        )
        return member.role
    except OrganizationMember.DoesNotExist:
        return None


def get_user_project_role(user: 'User', project: 'Project') -> Optional[str]:
    """Get user's role in specific project"""
    try:
        from projects.models import ProjectMember
        member = ProjectMember.objects.get(
            user=user,
            project=project,
            enabled=True
        )
        return member.role
    except ProjectMember.DoesNotExist:
        return None


def user_has_org_permission(user: 'User', organization: 'Organization', permission: str) -> bool:
    """Check if user has organization-level permission"""
    if not user or not user.is_authenticated:
        return False
    
    # Superusers always have permission
    if user.is_superuser:
        return True
        
    # Organization owners always have admin permissions
    if organization.created_by_id == user.id:
        return True
    
    # Check organization role
    org_role = get_user_org_role(user, organization)
    if not org_role:
        return False
        
    # Admin role has all permissions
    if org_role == 'admin':
        return True
        
    # Check specific role permissions
    role_permissions = RolePermissions.ORG_PERMISSIONS.get(org_role, set())
    return permission in role_permissions


def user_has_project_permission(user: 'User', project: 'Project', permission: str) -> bool:
    """Check if user has project-level permission"""
    if not user or not user.is_authenticated:
        return False
    
    # Superusers always have permission
    if user.is_superuser:
        return True
    
    # Check organization-level permissions first
    if user_has_org_permission(user, project.organization, permission):
        return True
    
    # Check project-level role
    project_role = get_user_project_role(user, project)
    if not project_role:
        return False
        
    # Check specific role permissions
    role_permissions = RolePermissions.PROJECT_PERMISSIONS.get(project_role, set())
    return permission in role_permissions


def user_can_access_project(user: 'User', project: 'Project') -> bool:
    """Check if user can access project at all"""
    return user_has_project_permission(user, project, 'projects.view')


def user_can_create_annotations(user: 'User', project: 'Project') -> bool:
    """Check if user can create annotations in project"""
    return user_has_project_permission(user, project, 'annotations.create')


def user_can_review_annotations(user: 'User', project: 'Project') -> bool:
    """Check if user can review/modify annotations in project"""
    return user_has_project_permission(user, project, 'annotations.change')


def user_can_manage_project(user: 'User', project: 'Project') -> bool:
    """Check if user can manage project settings"""
    return user_has_project_permission(user, project, 'projects.change')