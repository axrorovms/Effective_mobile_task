from rest_framework import viewsets, permissions
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from core.permissions import RoleBasedPermission

# Mock Serializer (we don't need real models for this part of the task)
from rest_framework import serializers

class MockSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
    owner_id = serializers.IntegerField()


# Mock Data Store
ORDERS = [
    {'id': 1, 'name': 'Order #1', 'description': 'First order', 'owner_id': 1},
    {'id': 2, 'name': 'Order #2', 'description': 'Second order', 'owner_id': 2},
]

PRODUCTS = [
    {'id': 1, 'name': 'Laptop', 'description': 'High-end laptop', 'owner_id': 1},
    {'id': 2, 'name': 'Phone', 'description': 'Smartphone', 'owner_id': 1},
]


class BaseMockViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated, RoleBasedPermission]
    parser_classes = (FormParser, MultiPartParser)
    resource_key = None # To be overridden
    mock_data = [] # To be overridden
    
    def list(self, request):
        # RoleBasedPermission 'has_permission' checks if role has access to the resource generally.
        # But we also need to filter based on 'can_read' vs 'can_read_all', 
        # which RoleBasedPermission handles in 'has_object_permission' for details, 
        # but for list, we need to filter the queryset manually here based on rule.
        
        # We need to fetch the rule again effectively, or trust the permission class did it.
        # But for 'list', we need to decide whether to return ALL or OWN.
        
        # Let's get the rule manually to help with filtering
        from core.models import AccessRoleRule
        try:
            rule = AccessRoleRule.objects.get(role=request.user.role, resource__key=self.resource_key)
        except AccessRoleRule.DoesNotExist:
             return Response([]) # Should be caught by permission class, but safety net.
             
        data = self.mock_data
        
        if rule.can_read_all:
            return Response(data)
            
        if rule.can_read:
            # Filter by owner
            # We assume owner_id matches user.id
            user_id = request.user.id
            filtered = [item for item in data if item['owner_id'] == user_id]
            return Response(filtered)
            
        return Response([])

    def retrieve(self, request, pk=None):
        # RoleBasedPermission 'has_object_permission' will handle access check.
        # We just need to find the object.
        pk = int(pk)
        item = next((i for i in self.mock_data if i['id'] == pk), None)
        
        if not item:
            return Response({"error": "Not found"}, status=404)
            
        # Mocking an object for permission check
        class MockObj:
            def __init__(self, data):
                self.owner = type('User', (), {'id': data['owner_id']})() 
                # We need comparison to work: obj.owner == request.user
                # Since request.user is a real model, and this is a mock...
                # We can't easily mock the owner field to be equal to request.user object.
                # So we might need to adjust RoleBasedPermission to handle ID comparison 
                # or just use a dummy object that proxies id.
                # Actually, standard Django auth checks identity.
                
                # Workaround: RoleBasedPermission checks:
                # if hasattr(obj, 'owner'): is_owner = (obj.owner == request.user)
                # Let's mock obj.owner to be the request.user IF IDs match, else a dummy.
                pass

        # To support our RoleBasedPermission which checks `obj.owner == request.user`,
        # we need to be careful.
        # Let's update RoleBasedPermission to also check owner_id if available?
        # Or just construct a MockObj that behaves correctly.
        
        # Simpler approach: verify ownership here manually if we want to support this without changing Permission class too much,
        # OR verify logic in Permission class.
        # Let's stick to valid object permission check.
        
        # We'll pass a simple object with an owner property that matches request.user if IDs match.
        class SimpleObj:
            def __init__(self, owner_id):
                self.owner_id = owner_id
            
            @property
            def owner(self):
                # Cheat: return request.user if id matches, else None (or strictly, we can't forge it easily)
                # But wait, `has_object_permission` receives `obj`.
                # If we create `obj` here, we don't have access to request.user inside this class definition trivially unless we pass it.
                return None 

        # Actually, let's just make RoleBasedPermission smarter?
        # Or just implement `check_object_permissions` manually?
        
        # Let's use a Dummy User for owner
        item_obj = SimpleObj(item['owner_id'])
        # But `is_owner = (obj.owner == request.user)` will fail if obj.owner is None or an ID.
        
        # Let's modify RoleBasedPermission to check `owner_id` too.
        # "if hasattr(obj, 'owner_id'): is_owner = (obj.owner_id == request.user.id)"
        
        self.check_object_permissions(request, item_obj)
        
        return Response(item)


class OrderViewSet(BaseMockViewSet):
    resource_key = 'orders'
    mock_data = ORDERS

class ProductViewSet(BaseMockViewSet):
    resource_key = 'products'
    mock_data = PRODUCTS
