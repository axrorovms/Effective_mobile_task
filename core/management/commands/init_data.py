from django.core.management.base import BaseCommand

from core.models import AccessRoleRule, BusinessElement, Role, User


class Command(BaseCommand):
    help = 'Initialize roles, resources, and rules'

    def handle(self, *args, **options):
        # 1. Create Roles
        admin_role, _ = Role.objects.get_or_create(
            name='admin', description='Administrator'
        )
        manager_role, _ = Role.objects.get_or_create(
            name='manager', description='Manager'
        )
        user_role, _ = Role.objects.get_or_create(
            name='user', description='Standard User'
        )

        # 2. Create Resources
        orders_res, _ = BusinessElement.objects.get_or_create(
            key='orders', description='Order Management'
        )
        products_res, _ = BusinessElement.objects.get_or_create(
            key='products', description='Product Management'
        )

        # 3. Create Rules
        # Admin: Full access
        for role in [admin_role]:
            for res in [orders_res, products_res]:
                AccessRoleRule.objects.get_or_create(
                    role=role, resource=res,
                    defaults={
                        'can_read': True, 'can_read_all': True,
                        'can_create': True,
                        'can_update': True, 'can_update_all': True,
                        'can_delete': True, 'can_delete_all': True
                    }
                )

        # Manager: Read All Orders, Update All Orders, Read All Products (Can't delete)
        AccessRoleRule.objects.get_or_create(
            role=manager_role, resource=orders_res,
            defaults={
                'can_read': True, 'can_read_all': True,
                'can_create': False,
                'can_update': True, 'can_update_all': True,
                'can_delete': False, 'can_delete_all': False
            }
        )
        AccessRoleRule.objects.get_or_create(
            role=manager_role, resource=products_res,
            defaults={
                'can_read': True, 'can_read_all': True,
                'can_create': True,
                'can_update': True, 'can_update_all': True,
                'can_delete': False, 'can_delete_all': False
            }
        )

        # User: Read Own Orders, Create Order. Read All Products.
        AccessRoleRule.objects.get_or_create(
            role=user_role, resource=orders_res,
            defaults={
                'can_read': True, 'can_read_all': False,
                'can_create': True,
                'can_update': True, 'can_update_all': False,  # Update own
                'can_delete': False, 'can_delete_all': False
            }
        )
        AccessRoleRule.objects.get_or_create(
            role=user_role, resource=products_res,
            defaults={
                'can_read': True, 'can_read_all': True,  # Public catalog
                'can_create': False,
                'can_update': False, 'can_update_all': False,
                'can_delete': False, 'can_delete_all': False
            }
        )

        # 4. Create Initial Users for testing
        if not User.objects.filter(email='admin@example.com').exists():
            User.objects.create_user(
                'admin@example.com', 'adminpass', role=admin_role
            )
            self.stdout.write(self.style.SUCCESS('Created admin@example.com'))

        if not User.objects.filter(email='manager@example.com').exists():
            User.objects.create_user(
                'manager@example.com', 'managerpass', role=manager_role
            )
            self.stdout.write(self.style.SUCCESS('Created manager@example.com'))

        if not User.objects.filter(email='user@example.com').exists():
            User.objects.create_user(
                'user@example.com', 'userpass', role=user_role
            )
            self.stdout.write(self.style.SUCCESS('Created user@example.com'))

        self.stdout.write(self.style.SUCCESS('Data initialization complete'))
