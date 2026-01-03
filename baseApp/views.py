from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView,ListView,CreateView
from django.shortcuts import render, redirect, HttpResponse,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views import View
from . models import (Account,Course,Module,StudentCourseEnroll,InstructorNotice,
                      StudentNotice,ModulePracticeExercise,RecentActivities,Reviews,UserModuleProgress)
import os
import math
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from django.http import FileResponse,JsonResponse
from .utils import update_watch_progress

# EMAIL
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode,urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage


# Handling Welcome Pages
class IndexPage(TemplateView):
    template_name = 'learningManagementSystem/leMagSy_index.html'
    # m=InstructorNotice.objects.all()
    u=Module.objects.get(id='02624d84-65c8-462b-9e1a-7d1e0a2f04f7')
    u.delete()
    # for i in u:
    #     i.delete()

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)

        context['acct']=Account.objects.all()
        context['courses']=Course.objects.all()
        context['success_gain']=UserModuleProgress.objects.all()
        return context


# Handling Registration/ Authentication
class UserLogin(View):
    template_name = 'learningManagementSystem/registration/login.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(
            request,
            email=email,
            password=password
        )

        if user is not None:
            login(request, user)  # create session
            messages.success(request, 'You are logged in..')
            return redirect("user-board", pk=self.request.user.id)
        else:
            messages.error(request, "Invalid Credentials..")
            return render(request, self.template_name)

class Registration(View):
    template_name = 'learningManagementSystem/registration/register.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        firstName=request.POST.get('first_name')
        lastName = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password=request.POST.get('confirm_password')
        is_instructor=request.POST.get('is_instructor')
        username = email.split('@')[0]
        if password != confirm_password:
            messages.error(request, 'Password does not match..')
            return render(request, self.template_name)
        else:
            try:
                user_check = Account.objects.get(email=email)
            except Account.DoesNotExist:
                user_check = None

            if user_check is  None:
                userReg=Account.objects.create(
                    firstName=firstName, lastName=lastName,
                    email=email, username=username,password=password
                )
                userReg.set_password(password)
                if is_instructor:
                    userReg.is_instructor=True
                userReg.save()
                messages.success(request, f'Successfully register {email}...')
                return redirect('activate_link')
            else:
                messages.error(request, 'Email is taken..')
                return render(request, self.template_name)

class ActivateLink(View):
    template_name = 'learningManagementSystem/registration/emailActivate.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get('email')
        try:
            user=Account.objects.get(email=email)
        except Account.DoesNotExist:
            user=None

        if user is not None:
            mail_subject = "Account activation mail"
            current_site = get_current_site(request)
            email_context = {
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user)
            }
            message = render_to_string("learningManagementSystem/registration/activationMail.html", email_context)
            emil_message = EmailMessage(mail_subject, message, to=[email])
            emil_message.send()
            messages.success(request,
                             f"Check {email} to confirm registration...")
            return render(request, self.template_name)
        else:
            messages.error(request, 'Email has not been registered...')
            return render(request, self.template_name)

def activateUser(request, uidb64, token):
    try:
        uid=urlsafe_base64_decode(uidb64).decode()
        user=Account._default_manager.get(pk=uid)
    except(TypeError,ValueError,OverflowError,Account.DoesNotExist):
        user=None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active=True
        user.save()
        messages.success(request, 'Completed registration...')
        return redirect('login')
    else:
        messages.error(request, 'Activation Failed.....')
        return redirect('activate_link')

def userLogOut(request):
    logout(request)
    messages.success(request, 'Logged Out....')
    return redirect('home')

class ResetPassword(View):
    template_name = 'learningManagementSystem/registration/emailActivate.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self,request):
        email = request.POST.get('email')
        try:
            user = Account.objects.get(email=email)
        except Account.DoesNotExist:
            user = None

        if user is not None:
            user_email = email
            mail_subject = " Reset password  mail"
            current_site = get_current_site(request)
            email_context = {
                'user_email':user_email,
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user)
            }
            message = render_to_string("learningManagementSystem/registration/passwordActivationMail.html", email_context)
            emil_message = EmailMessage(mail_subject, message, to=[user_email])
            emil_message.send()
            messages.success(request,f"Reset password confirmation has been sent to {user_email}")
            return render(request, self.template_name)
        else:
            messages.error(request, "THIS EMAIL ADDRESS DOES NOT EXIST")
            return render(request, self.template_name)

def confirmResetPassword(request, uidb64, token):
    if request.method=="POST":
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password==confirm_password:
            try:
                uid = urlsafe_base64_decode(uidb64).decode()
                user=Account._default_manager.get(pk=uid)
            except (TypeError, ValueError, OverflowError, Account.DoesNotExist):
                user = None
            if user is not None and default_token_generator.check_token(user, token):
                user.set_password(password)
                user.save()
                return redirect('login')
            else:
                return HttpResponse("BAD REQUEST")
        else:
            messages.error(request, "password does not match>> re-enter your password")
    return  render(request, "learningManagementSystem/registration/resetPassword.html")


# Handling Courses
class CourseList(TemplateView):
    template_name = 'learningManagementSystem/courses/courses_list.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        search=self.request.GET.get('search')
        category=self.request.GET.get('category')
        level=self.request.GET.get('level')
        if search:
            context['courses'] = Course.objects.filter(title__icontains=search,is_removed=False)
        elif level:
            if level=='beginner':
                context['courses'] = Course.objects.filter(beginner=True,is_removed=False)
            elif level=='intermediate':
                context['courses'] = Course.objects.filter(intermediate=True,is_removed=False)
            elif level =='advance':
                context['courses'] = Course.objects.filter(advance=True,is_removed=False)
            else:
                pass
        elif category:
            context['courses'] = Course.objects.filter(title__icontains=category,is_removed=False)
        elif category and level:
            if level=='beginner':
                context['courses'] = Course.objects.filter(title__icontains=category,beginner=True,is_removed=False)
            elif level=='intermediate':
                context['courses'] = Course.objects.filter(title__icontains=category,intermediate=True,is_removed=False)
            elif level =='advance':
                context['courses'] = Course.objects.filter(title__icontains=category,advance=True,is_removed=False)
        else:
            context['courses']=Course.objects.filter(is_removed=False)
        return context

class CourseDetails(View):
    template_name = 'learningManagementSystem/courses/course_detail.html'

    def get(self, request, pk):
        course=Course.objects.get(id=pk)
        course_module= Module.objects.filter(course=course,mdu_is_removed=False)
        context={'course_module':course_module, 'course':course}
        return render(request, self.template_name, context)

class CourseCreation(LoginRequiredMixin,View):
    page='course'
    template_name = 'learningManagementSystem/courses/createcourse.html'
    login_url = 'login'
    page = 'course'
    context = {'page': page}

    def get(self, request):
        return render(request, self.template_name, self.context)

    def post(self, request):
        today=timezone.localdate()
        course_title=request.POST.get('course_title')
        description = request.POST.get('description')
        course_cover = request.FILES.get('course_cover')
        course_level = request.POST.get('course_level')
        create_course=Course.objects.create(
            courseOwner=self.request.user,
            title=course_title, cusImage=course_cover,
            description=description,
        )
        if course_level == 'beginner':
            create_course.beginner=True
        elif course_level == 'intermediate':
            create_course.intermediate=True
        elif course_level == 'advance':
            create_course.advance=True
        create_course.save()

        # Student Notification
        uniq_container=[]
        try:
            enroll = StudentCourseEnroll.objects.filter(stdCourse__courseOwner=self.request.user)
        except StudentCourseEnroll.DoesNotExist:
            enroll = None

        if enroll is not None:
            for item in enroll:
                uniq_container.append(item.student)
            uniq_enroll=set(uniq_container)
            for element in uniq_enroll:
                StudentNotice.objects.create(
                    course_owner=self.request.user, course=create_course,
                    student=element,
                    comment=f'{self.request.user.firstName} {self.request.user.lastName} just Added new course titled:: {course_title}'
                )
        else:
            StudentNotice.objects.create(
                course_owner=self.request.user, course=create_course
            )
        try:
            retAct = RecentActivities.objects.get(ret_for=self.request.user, ret_created__date=today, ret_act_for='createCourse')
        except RecentActivities.DoesNotExist:
            retAct = None
        if retAct is None:
            RecentActivities.objects.create(
                ret_for=self.request.user,ret_act_for='createCourse',
                ret_comment=f'New Course has been added..'
            )
        else:
            retAct.num_action+=1
            retAct.save()
        messages.success(request,f'{course_title} course is added....')
        return render(request, self.template_name, self.context)

class ModuleCreation(LoginRequiredMixin,View):
    template_name = 'learningManagementSystem/courses/createModule.html'
    login_url = 'login'


    def get(self, request):
        courses = Course.objects.filter(courseOwner=request.user,is_removed=False)
        context={'courses':courses}
        return render(request, self.template_name, context)


    def post(self,request,*args, **kwargs):
        today=timezone.localdate()
        mod_level=int(request.POST.get('mod_level'))
        module_title=request.POST.get('module_title')
        description = request.POST.get('description')
        specialization = request.POST.get('specialization')
        duration = request.POST.get('duration')
        lesson = request.POST.get('lesson')
        module_cover = request.FILES.get('module_cover')
        module_video = request.FILES.get('module_video')
        module_doc = request.FILES.get('module_doc')
        course= request.POST.get('course')
        mod_course=Course.objects.get(id=course)

        cos_module=Module.objects.create(
            level=mod_level,course=mod_course,specialization=specialization,title=module_title,
            description=description, duration=duration,lesson=lesson,mduImage=module_cover,
            mduVideo=module_video
        )
        if module_doc:
            cos_module.mduDocs=module_doc
        cos_module.save()

        # Student Notification
        try:
            enroll = StudentCourseEnroll.objects.filter(stdCourse=mod_course)
        except StudentCourseEnroll.DoesNotExist:
            enroll = None

        if enroll is not None:
            for element in enroll:
                StudentNotice.objects.create(
                    course_owner=self.request.user, course=mod_course,
                    student=element.student, note_module=cos_module,
                    comment=f'New Module was added to {mod_course.title}..'
                )
        else:
            StudentNotice.objects.create(
                course_owner=self.request.user, course=mod_course
            )
        try:
            retAct = RecentActivities.objects.get(ret_for=self.request.user, ret_created__date=today, ret_act_for='createModule')
        except RecentActivities.DoesNotExist:
            retAct = None
        if retAct is None:
            RecentActivities.objects.create(
                ret_for=self.request.user,ret_act_for='createModule',
                ret_comment=f'You added new module to "{mod_course.title}" course.'
            )
        else:
            retAct.num_action+=1
            retAct.save()
        messages.success(request, 'Created.....')

        return redirect('create_module')

class EnrollCourse(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/courses/enrollment.html'
    login_url = 'login'

    def get(self, request, pk):
        return render(request, self.template_name)

    def post(self, request,pk):
        today=timezone.localdate()
        course=Course.objects.get(id=pk)
        try:
            check_enroll = StudentCourseEnroll.objects.get(student=request.user, stdCourse=course)
        except StudentCourseEnroll.DoesNotExist:
            check_enroll=None

        if check_enroll is not None:
            #print(check_enroll.student.username)
            messages.error(request,'You are already in this Course....')
            return redirect('course_list')
        else:
            course.numbStudent+=1
            course.save()
            StudentCourseEnroll.objects.create(
                student=self.request.user,stdCourse=course
            )
            # Handling Notification
            InstructorNotice.objects.create(
                course_owner=course.courseOwner,
                course=course,
                student=self.request.user,
                comment=f'{self.request.user.firstName} {self.request.user.lastName} just Enrolled..'
            )
            try:
                retAct = RecentActivities.objects.get(ret_for=self.request.user, ret_created__date=today,
                                                      ret_act_for='Enrolment')
            except RecentActivities.DoesNotExist:
                retAct = None
            if retAct is None:
                RecentActivities.objects.create(
                    ret_for=self.request.user,ret_act_for='Enrolment',
                    ret_comment=f'Just enroll a Course:: "{course.title}" by {course.courseOwner.firstName} {course.courseOwner.lastName}'
                )
            else:
                retAct.num_action += 1
                retAct.save()
            messages.success(request, 'Enrolled Successfully...')
            return redirect('enrolled_course')

class DisplayEnrolledCourse(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/courses/enrolledCourse.html'
    login_url = 'login'

    def get(self, request):
        course_enrolled=StudentCourseEnroll.objects.filter(student=self.request.user.id)
        context={'course_enrolled':course_enrolled}
        return render(request, self.template_name, context)

class EachEnrolledCourseDetail(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/courses/eachEnrolledCourse.html'
    login_url = 'login'

    def get(self, request,pk):
        course_module=[]
        course = Course.objects.get(id=pk)
        un_removed_module = Module.objects.filter(course=course,mdu_is_removed=False)
        removed_module=Module.objects.filter(course=course,mdu_is_removed=True)
        for item in removed_module:
            allowed_student=item.is_remove_allow_student.all()
            if request.user in allowed_student:
                course_module.append(item)

        for element in un_removed_module:
            course_module.append(element)
        module_count = len(course_module)
        context = {'course_module': course_module, 'course': course,'module_count':module_count}
        return render(request, self.template_name, context)


# Handling User Detail(DetailView)
class UserDashboard(LoginRequiredMixin, DetailView):
    template_name = 'learningManagementSystem/userDetails/dashboard.html'
    login_url = 'login'

    def get_queryset(self):
        user=Account.objects.filter(id=self.request.user.id)
        return user

    def get_context_data(self, **kwargs):
        today = timezone.localdate()
        one_day_back = today - timedelta(days=1)
        context=super().get_context_data(**kwargs)

        # Handling recommendation
        all_comp_mod=[]
        modul=[]
        recom_module=[]
        recom_module_list=[]
        final_recom_modules=[]
        mod_last_comp_lvl=0
        try:
            studEnroll=StudentCourseEnroll.objects.filter(student=self.request.user)
        except StudentCourseEnroll.DoesNotExist:
            studEnroll=None
        if studEnroll is not None:
            for item in studEnroll:
                each_course=item.stdCourse
                try:
                    latest_comp_course=UserModuleProgress.objects.filter(user=self.request.user,course_content=each_course, is_completed=True).order_by('-last_watched').first()
                except UserModuleProgress.DoesNotExist:
                    latest_comp_course=None
                if latest_comp_course is not None:
                    entire_comp_mod=UserModuleProgress.objects.filter(user=self.request.user,course_content=each_course, is_completed=True)
                    for i in entire_comp_mod:
                        all_comp_mod.append(i.module_content)
                        print(i.module_content)
                    latest_comp_mod=latest_comp_course.module_content
                    mod_last_comp_lvl+=latest_comp_mod.level
                    all_course_mod=Module.objects.filter(course=each_course)
                    for mod in all_course_mod:
                            modul.append(mod)

            if modul or all_comp_mod:
                for cm in modul:
                    if cm not in all_comp_mod:
                        recom_module.append(cm)
                        recom_module_list.append(cm.level)
# IF recom_module is empty, user is done with all module for the course then we recommend other entire new
# which has not been completed yet.
            if recom_module:
                #chose recom_module which is = min(recom_module_list)
                min_num=min(recom_module_list)
                for rec_mod_item in recom_module:
                    if rec_mod_item.level == min_num:
                        final_recom_modules.append(rec_mod_item)

    # Handling User progress
        courses = []
        comp_mod_list = []
        all_user_mod_list=[]
        course_and_percent_progress = []
        total_combined_percent = []
        context = super().get_context_data(**kwargs)
        enroll = StudentCourseEnroll.objects.filter(student=self.request.user)
        for element in enroll:
            courses.append(element.stdCourse)
        for item in courses:
            cos_module = Module.objects.filter(course=item)
            for md in cos_module:
                all_user_mod_list.append(md)
            comp_modl = UserModuleProgress.objects.filter(course_content=item, user=self.request.user)
            total_cos_module = cos_module.count()
            for k in comp_modl:
                if k.module_content in cos_module:
                    comp_mod_list.append(k.module_content)
            if total_cos_module != 0:
                l=len(comp_mod_list)
                percent = math.ceil((l*100)/total_cos_module)
                t = [item, percent]
                course_and_percent_progress.append(t)
        if all_user_mod_list and comp_mod_list:
            total_modl = len(all_user_mod_list)
            total_comp_modl=len(comp_mod_list)
            context['total_percent']=math.ceil((total_comp_modl*100)/total_modl)
        else:
            context['total_percent']=0

        context['coursesAdded'] = Course.objects.filter(courseOwner=self.request.user)
        context['notice'] = InstructorNotice.objects.filter(course_owner=self.request.user, is_read=False)
        context['studentNot'] = StudentNotice.objects.filter(student=self.request.user, is_read=False)
        if context['notice']:
            context['instructor'] = context['notice'][0]
        elif context['studentNot']:
            context['student'] = context['studentNot'][0]
        context['recent_act'] = RecentActivities.objects.filter(ret_for=self.request.user, ret_created__date=today)
        context['recommend'] = final_recom_modules
        context['allCompMod'] = len(all_comp_mod)
        return context

class UserProfile(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/userDetails/profile.html'
    login_url = 'login'

    def get(self, request, pk):
        enrolled_course=StudentCourseEnroll.objects.filter(student=request.user,is_removed=False)
        added_course=Course.objects.filter(courseOwner=request.user, is_removed=False)
        context={'enrolled_course':enrolled_course,'added_course':added_course}
        return render(request, self.template_name, context)


    def post(self, request, pk):
        user = Account.objects.get(id=self.request.user.id)
        firstName=request.POST.get('firstName')
        lastName = request.POST.get('lastName')
        email = request.POST.get('email')
        image = request.FILES.get('proPict')
        contact = request.POST.get('contact')
        user.firstName=firstName
        user.lastName=lastName
        user.email=email
        user.profImage=image
        user.phone_number=contact
        user.save()
        RecentActivities.objects.create(
            ret_for=self.request.user,
            ret_comment=f'You just Updated your Profile..'
        )
        messages.success(request, 'Updated Successfully....')
        return redirect('user-profile', pk=pk)

class UserProgress(LoginRequiredMixin, DetailView):
    template_name = 'learningManagementSystem/userDetails/progress.html'
    login_url = 'login'

    def get_queryset(self):
        user=Account.objects.filter(id=self.request.user.id)
        return user

    # Note if t=total module in a course, c= number of completed module in course
    # % progress = ( (c*100)/t )
    def get_context_data(self, **kwargs):
        courses=[]
        general_comp_mod_list=[]
        completed_mod=[]
        course_and_percent_progress=[]
        total_combined_percent=[]
        all_user_mod_list=[]
        context = super().get_context_data(**kwargs)
        enroll=StudentCourseEnroll.objects.filter(student=self.request.user)
        for element in enroll:
            courses.append(element.stdCourse)
        for item in courses:
            comp_mod_list=[]
            cos_module = Module.objects.filter(course=item)
            for md in cos_module:
                all_user_mod_list.append(md)
            comp_modl = UserModuleProgress.objects.filter(course_content=item,user=self.request.user)
            total_cos_module =cos_module.count()
            for k in comp_modl:
                completed_mod.append(k)
                if k.module_content in cos_module:
                    comp_mod_list.append(k.module_content)
                    general_comp_mod_list.append(k.module_content)
            if total_cos_module != 0:
                percent=math.ceil((len(comp_mod_list)*100)/total_cos_module)
                t=[item,percent]
                course_and_percent_progress.append(t)

        if all_user_mod_list and general_comp_mod_list:
            total_modl = len(all_user_mod_list)
            total_comp_modl = len(general_comp_mod_list)
            context['total_percent'] = math.ceil((total_comp_modl * 100) / total_modl)
        else:
            context['total_percent'] = 0.0
        # get sum of total percent for entire enrolled course
        for j in course_and_percent_progress:
            l=j[1]
            total_combined_percent.append(l)
        if total_combined_percent:
            context['completed_mod']=completed_mod
            context['top_perform']=math.ceil(max(total_combined_percent))
            #context['total_percent']=sum(total_combined_percent)
        else:
            context['completed_mod'] = None
            context['top_perform'] = 0

        context['course_and_percent_progress']=course_and_percent_progress
        return context

class UserActivity(LoginRequiredMixin, DetailView):
    template_name = 'learningManagementSystem/userDetails/activity.html'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        today = timezone.localdate()
        one_day_back = today - timedelta(days=1)
        context = super().get_context_data(**kwargs)
        try:
            unwantedRetAct=RecentActivities.objects.filter(ret_for=self.request.user, ret_created__date=one_day_back)
        except RecentActivities.DoesNotExist:
            unwantedRetAct=None
        if unwantedRetAct:
            for act in unwantedRetAct:
                act.delete()
        context['recent_act'] = RecentActivities.objects.filter(ret_for=self.request.user, ret_created__date=today)
        return context

    def get_queryset(self):
        user=Account.objects.filter(id=self.request.user.id)
        return user

class DisplayNotification(LoginRequiredMixin, TemplateView):
    template_name = 'learningManagementSystem/userDetails/notification.html'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['notice']=InstructorNotice.objects.filter(course_owner=self.request.user)
        context['studentNot'] = StudentNotice.objects.filter(student=self.request.user)
        for element in context['notice']:
            element.is_read=True
            element.save()

        for element in context['studentNot']:
            element.is_read = True
            element.save()
        st=StudentNotice.objects.all()
        return context

class DisplayUserAddedCourse(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/userDetails/userAddedCourse.html'
    login_url = 'login'

    def get(self, request):
        search=request.GET.get('search')
        course=Course.objects.filter(courseOwner=request.user, is_removed=False)
        if search:
            course = Course.objects.filter(courseOwner=request.user, is_removed=False,title__icontains=search)
        context={'course':course}
        return render(request, self.template_name, context)

class UserDeleteAction(LoginRequiredMixin, View):
    template_name = 'learningManagementSystem/userDetails/deletePerm.html'
    login_url = 'login'

    def get(self, request,pk,del_obj):
        return  render(request, self.template_name)

    def post(self,request,pk,del_obj):
        if del_obj == 'del_course':
            course=Course.objects.get(id=pk)
            course.is_removed=True
            course.save()
        elif del_obj == 'del_module':
            module = Module.objects.get(id=pk)
            try:
                enrolledStudents=StudentCourseEnroll.objects.filter(stdCourse=module.course)
            except:
                enrolledStudents=None
            if enrolledStudents is not None:
                for element in enrolledStudents:
                    module.is_remove_allow_student.add(element.student)
            module.mdu_is_removed = True
            module.save()
        elif del_obj == 'del_exercise':
            exs=ModulePracticeExercise.objects.get(id=pk)
            exs.is_removed=True
            exs.save()
        messages.success(request, 'Deleted successfully..')
        return redirect('user-board', pk=request.user.id)



# Handling Quiz Module Content
class ModuleDetail(LoginRequiredMixin,View):
    template_name = 'learningManagementSystem/quiz_module/module_detail.html'
    login_url = 'login'
    today=timezone.localdate()

    def get(self, request, pk):
        course_module=Module.objects.get(id=pk)
        module_reviews=Reviews.objects.filter(rev_module=course_module, is_remove=False)
        context={'course_module':course_module,'module_reviews':module_reviews}
        try:
            ins_note = InstructorNotice.objects.get(student=self.request.user, modl=course_module, for_course_start=True,created__date=self.today)
        except InstructorNotice.DoesNotExist:
            ins_note = None

        if ins_note is None:
            if course_module.course.courseOwner != self.request.user:
                InstructorNotice.objects.create(
                    course_owner=course_module.course.courseOwner, course=course_module.course,
                    student=self.request.user,for_course_start=True,modl=course_module,
                    comment=f'{self.request.user.firstName} {self.request.user.lastName} started Module::"{course_module.title}"'
                )
        elif course_module.course.courseOwner == self.request.user:
            pass
        else:
            pass

        try:
            retAct = RecentActivities.objects.get(ret_for=self.request.user, modl=course_module, ret_act_for='moduleDetail')
        except RecentActivities.DoesNotExist:
            retAct = None
        if not retAct:
            RecentActivities.objects.create(
                ret_for=self.request.user,ret_act_for='moduleDetail',modl=course_module,
                ret_comment=f'You Opened "{course_module.title}" Module in "{course_module.course.title}" Course..'
            )
        else:
            retAct.num_action += 1
            retAct.save()

        return render(request, self.template_name, context)
    def post(self,request, pk):
        comment_video=request.POST.get('comment_video')
        course_module = Module.objects.get(id=pk)
        Reviews.objects.create(
            rev_module=course_module,comment=comment_video, rev_by=self.request.user
        )
        try:
            retAct = RecentActivities.objects.get(ret_for=self.request.user, ret_created__date=self.today, ret_act_for='moduleReview')
        except RecentActivities.DoesNotExist:
            retAct = None
        if retAct is None:
            RecentActivities.objects.create(
                ret_for=self.request.user,ret_act_for='moduleReview',
                ret_comment=f'You Commented "{course_module.title}" Module ....'
            )
        else:
            #print(retAct)
            retAct.num_action += 1
            retAct.save()

        if course_module.course.courseOwner == self.request.user:
            pass
        else:
            InstructorNotice.objects.create(
                course_owner=course_module.course.courseOwner, course=course_module.course,
                student=self.request.user,
                comment=f'{self.request.user.firstName} {self.request.user.lastName} Commented on Module::"{course_module.title}"'
            )
        return redirect('courseDetail',pk=pk)

class DisplayExercise(LoginRequiredMixin,View):
    template_name = 'learningManagementSystem/quiz_module/displayExercise.html'
    login_url = 'login'

    def get(self, request, pk):
        module_exs=Module.objects.get(id=pk)
        prac_exs=ModulePracticeExercise.objects.filter(exs_module=module_exs, is_removed=False)
        context={'prac_exs':prac_exs, 'module_exs':module_exs}
        return render(request, self.template_name, context)

def allPkDownLoad(request, pk, doc_type):
    if doc_type == 'module_doc':
        report = Module.objects.get(id=pk)
        file_url = report.mduDocs.url
        file_name = file_url.split('/')[-1]
        file_path = os.path.join(settings.MEDIA_ROOT, f'media/material/modules/Docs/{file_name}')
        report_download_file = open(file_path, 'rb')
        return FileResponse(report_download_file)

class Quiz(TemplateView):
    template_name = 'learningManagementSystem/quiz_module/quiz.html'

class CreatePracticeQuestion(LoginRequiredMixin,View):
    template_name = 'learningManagementSystem/quiz_module/createPracticeExercise.html'
    login_url = 'login'

    def get(self, request):
        course_module = Module.objects.filter(course__courseOwner=self.request.user,course__is_removed=False)
        context = {'course_module': course_module}
        return render(request, self.template_name, context)

    def post(self, request):
        today=timezone.localdate()
        prac_module=request.POST.get('prac_module')
        exercise = request.POST.get('exercise')
        solution = request.POST.get('solution')
        difficulty = request.POST.get('difficulty')
        mdu=Module.objects.get(id=prac_module)
        prac_course=mdu.course
        ModulePracticeExercise.objects.create(
            exs_owner=self.request.user, exs_module=mdu,
            exs_question=exercise, exs_solution=solution, exs_dift_level=difficulty
        )
        # Student Notification
        try:
            enroll=StudentCourseEnroll.objects.filter(stdCourse=prac_course)
        except StudentCourseEnroll.DoesNotExist:
            enroll=None

        if enroll is not None:
            for element in enroll:
                StudentNotice.objects.create(
                    course_owner=self.request.user, course=prac_course,
                    student=element.student, note_module=mdu,
                    comment=f'Practice Exercise was added to {mdu.title}'
                )
        else:
            StudentNotice.objects.create(
                course_owner=self.request.user, course=prac_course
            )
        try:
            retAct = RecentActivities.objects.get(ret_for=self.request.user, ret_created__date=today,
                                                  ret_act_for='addExercise')
        except RecentActivities.DoesNotExist:
            retAct = None
        if retAct is None:
            RecentActivities.objects.create(
                ret_for=self.request.user,ret_act_for='addExercise',
                ret_comment=f'You just added an exercise to "{mdu.title}" module'
            )
        else:
            retAct.num_action += 1
            retAct.save()
        messages.success(request, 'Exercise Added')
        return redirect('practice_exercise')

class UserTrackModuleWatch(LoginRequiredMixin,View):
    login_url = 'login'

    def get(self,request, pk):
        module = get_object_or_404(Module, id=pk)
        watched_seconds = float(request.GET.get("watched", 0))  # value sent from frontend

        progress = update_watch_progress(request,request.user, module, watched_seconds)

        return JsonResponse({
            "status": "updated",
            "completed": progress.is_completed,
            "watched_seconds": progress.watched_seconds
        })

class DisplayRecommendedModule(LoginRequiredMixin,View):
    login_url = 'login'

    def get(self, request, pk):
        return redirect('courseDetail',pk=pk)





