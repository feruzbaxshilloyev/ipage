from django.urls import path
from . import views

app_name = 'app'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('social/add/', views.add_social_link_view, name='add_social_link'),
    path('social/delete/<int:pk>/', views.delete_social_link_view, name='delete_social_link'),
    path('theme/create/', views.theme_setting_view, name='theme_setting'),
    path('theme/select/', views.theme_setting_view, name='theme_select'),

    path('u/<slug:username_slug>/', views.public_profile_view, name='public_profile'),
    path('themes/', views.themes, name='themes'),
    path('theme/edit/<int:theme_id>/', views.theme_edit_view, name='theme_edit'),
    path('theme/delete/<int:theme_id>/', views.theme_delete_view, name='theme_delete'),
    path('theme/activate/<int:theme_id>/', views.theme_activate_view, name='theme_activate'),

    path('statistics/', views.statistics_view, name='statistics'),
    path('api/statistics/', views.statistics_api, name='statistics_api'),
    path('export/statistics/', views.statistics_api, name='statistics_api'),
    path('profile/delete-cover/', views.delete_cover_image, name='delete_cover'),
    path('profile/delete-avatar/', views.delete_avatar_image, name='delete_avatar'),
    # path('profile/delete-image-ajax/', views.delete_image_ajax, name='delete_image_ajax'),
    path('link/<int:link_id>/click/', views.track_link_click, name='track_link_click'),
    path('link/edit/<int:link_id>/', views.edit_social_link_view, name='edit_social_link'),

    path('links/reorder/', views.reorder_links_view, name='reorder_links'),
    path('links/reorder-ajax/', views.reorder_links_ajax, name='reorder_links_ajax'),
    path('links/auto-reorder/', views.auto_reorder_links, name='auto_reorder_links'),
    path('links/get-order/', views.get_links_order, name='get_links_order'),

    path('about/', views.about_view, name='about'),

    # Comment CRUD
    path('about/add-comment/', views.add_comment_view, name='add_comment'),
    path('about/edit-comment/<int:comment_id>/', views.edit_comment_view, name='edit_comment'),
    path('about/delete-comment/<int:comment_id>/', views.delete_comment_view, name='delete_comment'),

    # Reply CRUD
    path('about/add-reply/', views.add_reply_view, name='add_reply'),
    path('about/edit-reply/<int:reply_id>/', views.edit_reply_view, name='edit_reply'),
    path('about/delete-reply/<int:reply_id>/', views.delete_reply_view, name='delete_reply'),

    # Like/Dislike
    path('about/comment/<int:comment_id>/like/', views.like_comment_view, name='like_comment'),
    path('about/comment/<int:comment_id>/dislike/', views.dislike_comment_view, name='dislike_comment'),
    path('about/reply/<int:reply_id>/like/', views.like_reply_view, name='like_reply'),
    path('about/reply/<int:reply_id>/dislike/', views.dislike_reply_view, name='dislike_reply'),

]