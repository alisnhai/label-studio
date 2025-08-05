"""
Tests for Role-Based Access Control (RBAC) system
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from organizations.models import Organization, OrganizationMember
from projects.models import Project, ProjectMember
from core.rbac import (
    user_has_org_permission, 
    user_has_project_permission,
    user_can_access_project,
    user_can_create_annotations,
    user_can_review_annotations,
    user_can_manage_project
)

User = get_user_model()


class RBACTestCase(TestCase):
    """Test Role-Based Access Control functionality"""
    
    def setUp(self):
        """Set up test data"""
        # Create users
        self.admin_user = User.objects.create_user(
            email='admin@test.com',
            password='testpass'
        )
        self.reviewer_user = User.objects.create_user(
            email='reviewer@test.com', 
            password='testpass'
        )
        self.annotator_user = User.objects.create_user(
            email='annotator@test.com',
            password='testpass'
        )
        self.external_user = User.objects.create_user(
            email='external@test.com',
            password='testpass'
        )
        
        # Create organization
        self.organization = Organization.objects.create(
            title='Test Organization',
            created_by=self.admin_user
        )
        
        # Create organization memberships with roles
        OrganizationMember.objects.create(
            user=self.admin_user,
            organization=self.organization,
            role='admin'
        )
        OrganizationMember.objects.create(
            user=self.reviewer_user,
            organization=self.organization,
            role='reviewer'
        )
        OrganizationMember.objects.create(
            user=self.annotator_user,
            organization=self.organization,
            role='annotator'
        )
        
        # Create project
        self.project = Project.objects.create(
            title='Test Project',
            organization=self.organization,
            created_by=self.admin_user
        )
        
        # Create project memberships
        ProjectMember.objects.create(
            user=self.reviewer_user,
            project=self.project,
            role='reviewer'
        )
        ProjectMember.objects.create(
            user=self.annotator_user,
            project=self.project,
            role='annotator'
        )

    def test_organization_permissions(self):
        """Test organization-level permissions"""
        # Admin should have all permissions
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'organizations.view'))
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'organizations.change'))
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'projects.create'))
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'projects.delete'))
        
        # Reviewer should have limited permissions
        self.assertTrue(user_has_org_permission(self.reviewer_user, self.organization, 'projects.view'))
        self.assertTrue(user_has_org_permission(self.reviewer_user, self.organization, 'annotations.change'))
        self.assertFalse(user_has_org_permission(self.reviewer_user, self.organization, 'projects.delete'))
        self.assertFalse(user_has_org_permission(self.reviewer_user, self.organization, 'organizations.change'))
        
        # Annotator should have minimal permissions
        self.assertTrue(user_has_org_permission(self.annotator_user, self.organization, 'projects.view'))
        self.assertTrue(user_has_org_permission(self.annotator_user, self.organization, 'annotations.create'))
        self.assertFalse(user_has_org_permission(self.annotator_user, self.organization, 'annotations.delete'))
        self.assertFalse(user_has_org_permission(self.annotator_user, self.organization, 'projects.change'))
        
        # External user should have no permissions
        self.assertFalse(user_has_org_permission(self.external_user, self.organization, 'organizations.view'))

    def test_project_permissions(self):
        """Test project-level permissions"""
        # Admin (via org role) should have all project permissions
        self.assertTrue(user_has_project_permission(self.admin_user, self.project, 'projects.view'))
        self.assertTrue(user_has_project_permission(self.admin_user, self.project, 'projects.change'))
        self.assertTrue(user_has_project_permission(self.admin_user, self.project, 'annotations.delete'))
        
        # Reviewer should have review permissions
        self.assertTrue(user_has_project_permission(self.reviewer_user, self.project, 'projects.view'))
        self.assertTrue(user_has_project_permission(self.reviewer_user, self.project, 'annotations.view'))
        self.assertTrue(user_has_project_permission(self.reviewer_user, self.project, 'annotations.change'))
        self.assertTrue(user_has_project_permission(self.reviewer_user, self.project, 'annotations.delete'))
        self.assertFalse(user_has_project_permission(self.reviewer_user, self.project, 'projects.change'))
        
        # Annotator should have annotation creation permissions only
        self.assertTrue(user_has_project_permission(self.annotator_user, self.project, 'projects.view'))
        self.assertTrue(user_has_project_permission(self.annotator_user, self.project, 'annotations.create'))
        self.assertTrue(user_has_project_permission(self.annotator_user, self.project, 'annotations.view'))
        self.assertTrue(user_has_project_permission(self.annotator_user, self.project, 'annotations.change'))
        self.assertFalse(user_has_project_permission(self.annotator_user, self.project, 'annotations.delete'))
        
        # External user should have no permissions
        self.assertFalse(user_has_project_permission(self.external_user, self.project, 'projects.view'))

    def test_helper_functions(self):
        """Test convenience helper functions"""
        # Test user_can_access_project
        self.assertTrue(user_can_access_project(self.admin_user, self.project))
        self.assertTrue(user_can_access_project(self.reviewer_user, self.project))
        self.assertTrue(user_can_access_project(self.annotator_user, self.project))
        self.assertFalse(user_can_access_project(self.external_user, self.project))
        
        # Test user_can_create_annotations
        self.assertTrue(user_can_create_annotations(self.admin_user, self.project))
        self.assertFalse(user_can_create_annotations(self.reviewer_user, self.project))  # Reviewers review, don't create
        self.assertTrue(user_can_create_annotations(self.annotator_user, self.project))
        self.assertFalse(user_can_create_annotations(self.external_user, self.project))
        
        # Test user_can_review_annotations
        self.assertTrue(user_can_review_annotations(self.admin_user, self.project))
        self.assertTrue(user_can_review_annotations(self.reviewer_user, self.project))
        self.assertFalse(user_can_review_annotations(self.annotator_user, self.project))  # Annotators can't delete
        self.assertFalse(user_can_review_annotations(self.external_user, self.project))
        
        # Test user_can_manage_project
        self.assertTrue(user_can_manage_project(self.admin_user, self.project))
        self.assertFalse(user_can_manage_project(self.reviewer_user, self.project))
        self.assertFalse(user_can_manage_project(self.annotator_user, self.project))
        self.assertFalse(user_can_manage_project(self.external_user, self.project))

    def test_superuser_permissions(self):
        """Test that superusers always have permission"""
        superuser = User.objects.create_superuser(
            email='super@test.com',
            password='testpass'
        )
        
        # Superuser should have all permissions even without explicit roles
        self.assertTrue(user_has_org_permission(superuser, self.organization, 'organizations.delete'))
        self.assertTrue(user_has_project_permission(superuser, self.project, 'projects.delete'))
        self.assertTrue(user_can_manage_project(superuser, self.project))

    def test_organization_owner_permissions(self):
        """Test that organization owners have admin permissions"""
        # Admin user is the organization creator, should have admin permissions
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'organizations.change'))
        self.assertTrue(user_has_org_permission(self.admin_user, self.organization, 'projects.delete'))

    def test_user_model_helper_methods(self):
        """Test helper methods added to User model"""
        # Test get_organization_role
        self.assertEqual(self.admin_user.get_organization_role(self.organization), 'admin')
        self.assertEqual(self.reviewer_user.get_organization_role(self.organization), 'reviewer')
        self.assertEqual(self.annotator_user.get_organization_role(self.organization), 'annotator')
        self.assertIsNone(self.external_user.get_organization_role(self.organization))
        
        # Test get_project_role
        self.assertEqual(self.reviewer_user.get_project_role(self.project), 'reviewer')
        self.assertEqual(self.annotator_user.get_project_role(self.project), 'annotator')
        self.assertIsNone(self.admin_user.get_project_role(self.project))  # Admin has org-level access
        
        # Test is_organization_admin
        self.assertTrue(self.admin_user.is_organization_admin(self.organization))
        self.assertFalse(self.reviewer_user.is_organization_admin(self.organization))
        
        # Test permission check methods
        self.assertTrue(self.annotator_user.can_access_project(self.project))
        self.assertTrue(self.annotator_user.can_create_annotations(self.project))
        self.assertFalse(self.annotator_user.can_manage_project(self.project))

    def test_project_member_role_methods(self):
        """Test role checking methods on ProjectMember model"""
        reviewer_membership = ProjectMember.objects.get(user=self.reviewer_user, project=self.project)
        annotator_membership = ProjectMember.objects.get(user=self.annotator_user, project=self.project)
        
        # Test role checking methods
        self.assertTrue(reviewer_membership.is_reviewer())
        self.assertFalse(reviewer_membership.is_annotator())
        self.assertFalse(reviewer_membership.is_manager())
        
        self.assertTrue(annotator_membership.is_annotator())
        self.assertFalse(annotator_membership.is_reviewer())
        self.assertFalse(annotator_membership.is_manager())

    def test_organization_member_role_methods(self):
        """Test role checking methods on OrganizationMember model"""
        admin_membership = OrganizationMember.objects.get(user=self.admin_user, organization=self.organization)
        reviewer_membership = OrganizationMember.objects.get(user=self.reviewer_user, organization=self.organization)
        annotator_membership = OrganizationMember.objects.get(user=self.annotator_user, organization=self.organization)
        
        # Test role checking methods
        self.assertTrue(admin_membership.is_admin())
        self.assertFalse(admin_membership.is_reviewer())
        self.assertFalse(admin_membership.is_annotator())
        
        self.assertTrue(reviewer_membership.is_reviewer())
        self.assertFalse(reviewer_membership.is_admin())
        self.assertFalse(reviewer_membership.is_annotator())
        
        self.assertTrue(annotator_membership.is_annotator())
        self.assertFalse(annotator_membership.is_admin())
        self.assertFalse(annotator_membership.is_reviewer())