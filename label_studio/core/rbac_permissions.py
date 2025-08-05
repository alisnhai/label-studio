"""
Django REST Framework permission classes for RBAC integration
"""
from rest_framework.permissions import BasePermission
from core.rbac import user_has_project_permission, user_has_org_permission


class ProjectPermission(BasePermission):
    """
    Custom permission class for project-based RBAC
    """
    
    def has_permission(self, request, view):
        """Check if user has basic authentication"""
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """Check if user has permission for specific project object"""
        # Get the project object
        project = getattr(obj, 'project', obj)
        
        # Map HTTP methods to permissions
        permission_map = {
            'GET': 'projects.view',
            'POST': 'projects.change',  # Creating resources within project
            'PUT': 'projects.change',
            'PATCH': 'projects.change', 
            'DELETE': 'projects.delete',
        }
        
        required_permission = permission_map.get(request.method, 'projects.view')
        return user_has_project_permission(request.user, project, required_permission)


class AnnotationPermission(BasePermission):
    """
    Permission class for annotation-specific operations
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Get the project from annotation
        project = getattr(obj, 'project', getattr(obj, 'task', {}).project)
        
        permission_map = {
            'GET': 'annotations.view',
            'POST': 'annotations.create',
            'PUT': 'annotations.change',
            'PATCH': 'annotations.change',
            'DELETE': 'annotations.delete',
        }
        
        required_permission = permission_map.get(request.method, 'annotations.view')
        return user_has_project_permission(request.user, project, required_permission)


class TaskPermission(BasePermission):
    """
    Permission class for task-specific operations
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        project = getattr(obj, 'project', obj)
        
        permission_map = {
            'GET': 'tasks.view',
            'POST': 'tasks.create',
            'PUT': 'tasks.change',
            'PATCH': 'tasks.change',
            'DELETE': 'tasks.delete',
        }
        
        required_permission = permission_map.get(request.method, 'tasks.view')
        return user_has_project_permission(request.user, project, required_permission)


class OrganizationPermission(BasePermission):
    """
    Permission class for organization-level operations
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        permission_map = {
            'GET': 'organizations.view',
            'POST': 'organizations.change',
            'PUT': 'organizations.change',
            'PATCH': 'organizations.change',
            'DELETE': 'organizations.delete',
        }
        
        required_permission = permission_map.get(request.method, 'organizations.view')
        return user_has_org_permission(request.user, obj, required_permission)


class RoleBasedPermission(BasePermission):
    """
    Generic role-based permission class that can be configured per view
    """
    
    def __init__(self, required_permission=None, get_object_func=None):
        self.required_permission = required_permission
        self.get_object_func = get_object_func
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if self.get_object_func:
            target_obj = self.get_object_func(obj)
        else:
            target_obj = obj
            
        if hasattr(target_obj, 'organization') and not hasattr(target_obj, 'project'):
            # Organization-level object
            return user_has_org_permission(request.user, target_obj.organization, self.required_permission)
        elif hasattr(target_obj, 'project'):
            # Project-level object  
            return user_has_project_permission(request.user, target_obj.project, self.required_permission)
        else:
            # Direct project or organization
            if hasattr(target_obj, 'members'):  # Likely a project
                return user_has_project_permission(request.user, target_obj, self.required_permission)
            else:  # Likely an organization
                return user_has_org_permission(request.user, target_obj, self.required_permission)


# Helper functions to create specific permission instances
def annotation_create_permission():
    return RoleBasedPermission(
        required_permission='annotations.create',
        get_object_func=lambda obj: getattr(obj, 'project', getattr(obj, 'task').project)
    )

def annotation_review_permission():
    return RoleBasedPermission(
        required_permission='annotations.change',
        get_object_func=lambda obj: getattr(obj, 'project', getattr(obj, 'task').project)
    )

def project_manage_permission():
    return RoleBasedPermission(required_permission='projects.change')