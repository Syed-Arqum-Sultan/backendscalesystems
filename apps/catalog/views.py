from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import MenuItem, Restaurant
from apps.catalog.serializers import MenuItemSerializer, RestaurantSerializer
from apps.catalog.services import CatalogService
from apps.identity.permissions import IsRestaurant


class RestaurantListCreateView(generics.ListCreateAPIView):
    serializer_class = RestaurantSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsRestaurant()]

    def get_queryset(self):
        return CatalogService.list_restaurants()

    def perform_create(self, serializer):
        serializer.save(owner_id=self.request.user.id)


class RestaurantDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RestaurantSerializer
    queryset = Restaurant.objects.all()


class MenuListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsRestaurant()]

    def get(self, request, restaurant_id):
        items = CatalogService.get_menu(restaurant_id)
        return Response(MenuItemSerializer(items, many=True).data)

    def post(self, request, restaurant_id):
        restaurant = CatalogService.get_restaurant(restaurant_id)
        if restaurant.owner_id != request.user.id and not request.user.is_platform_admin:
            return Response({"error": {"code": "forbidden", "message": "Not owner"}}, status=403)
        data = {**request.data, "restaurant": restaurant.id}
        serializer = MenuItemSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save()
        CatalogService.invalidate_menu_cache(restaurant_id)
        return Response(MenuItemSerializer(item).data, status=status.HTTP_201_CREATED)


class MenuItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = MenuItemSerializer
    queryset = MenuItem.objects.all()

    def get_permissions(self):
        if self.request.method == "GET":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsRestaurant()]

    def perform_update(self, serializer):
        item = serializer.save()
        CatalogService.invalidate_menu_cache(item.restaurant_id)

    def perform_destroy(self, instance):
        rid = instance.restaurant_id
        instance.delete()
        CatalogService.invalidate_menu_cache(rid)
