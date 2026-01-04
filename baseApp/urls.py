from django.urls import path
from . import views


urlpatterns = [
    path('', views.IndexPage.as_view(), name="home"),

# Handle delete Operation
    path('all-delete/<uuid:pk>/<str:del_obj>/', views.UserDeleteAction.as_view(), name='delete'),

# Handling Quiz Module
    path('module-content/<uuid:pk>/', views.ModuleDetail.as_view(), name='courseDetail'),
    path('display-recommend-module/<uuid:pk>/',views.DisplayRecommendedModule.as_view(),name='recomd_module'),
    path('Quiz-content/', views.Quiz.as_view(), name='quiz_content'),
    path('all-download/<uuid:pk>/<str:doc_type>/', views.allPkDownLoad, name='all_download'),
    path('add-practice-exercise/', views.CreatePracticeQuestion.as_view(), name='practice_exercise'),
    path('display-exercise/<uuid:pk>/', views.DisplayExercise.as_view(), name='display_exercise'),
    path('track-user-mod-progress/<uuid:pk>/',views.UserTrackModuleWatch.as_view(), name='mod_progress'),


# Handling Courses
    path('course-list/', views.CourseList.as_view(), name='course_list'),
    path('course-details/<uuid:pk>/', views.CourseDetails.as_view(), name='course_detail'),
    path('create-course/', views.CourseCreation.as_view(), name="create_course"),
    path('create-module/', views.ModuleCreation.as_view(), name="create_module"),
    path('course-enrollment/<uuid:pk>/', views.EnrollCourse.as_view(), name='enroll'),
    path('enrolled-course/', views.DisplayEnrolledCourse.as_view(), name="enrolled_course"),
    path('each-enrolled-course/<uuid:pk>/', views.EachEnrolledCourseDetail.as_view(), name='each_enrolled_detail'),


# Handling Registration/ Authentication
    path('login-page/', views.UserLogin.as_view(), name='login'),
    path('login-out/', views.userLogOut, name='logout'),
    path('registration/', views.Registration.as_view(), name='user_reg'),
    path('activation-link/', views.ActivateLink.as_view(), name='activate_link'),
    path('activation/<uidb64>/<token>/', views.activateUser, name='activate'),
    path('reset-user-password/', views.ResetPassword.as_view(), name='reset_password'),
    path('confirm-change-password/<uidb64>/<token>/', views.confirmResetPassword, name='confirm_reset_password'),

# Handling User Detail
    path('dashboard/<uuid:pk>/', views.UserDashboard.as_view(), name='user-board'),
    path('profile/<uuid:pk>/', views.UserProfile.as_view(), name='user-profile'),
    path('progress/<uuid:pk>/', views.UserProgress.as_view(), name='user-progress'),
    path('activity/<uuid:pk>/', views.UserActivity.as_view(), name='user-activity'),
    path('instructor-notification/', views.DisplayNotification.as_view(), name='inst_notice'),
    path('your-added-course/',views.DisplayUserAddedCourse.as_view(), name='your_course'),
]