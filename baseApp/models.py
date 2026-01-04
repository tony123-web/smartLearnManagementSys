from django.core.validators import FileExtensionValidator
from django.db import models
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager
import uuid

# Create your models here.

class AccountUserManager(BaseUserManager):
    def create_user(self,firstName, lastName, email, username, password):
        if not email:
            raise ValueError('this field cannot be empty')

        user= self.model(
            firstName=firstName,
            lastName=lastName,
            email=self.normalize_email(email),
            username=username
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, firstName, lastName, email, username, password):
        user=self.create_user(
            firstName=firstName,
            lastName=lastName,
            email=self.normalize_email(email),
            username=username,
            password=password
        )

        user.is_superuser=True
        user.is_staff=True
        user.is_admin=True
        user.is_active=True
        user.save(using=self._db)
        return user

class Account(AbstractBaseUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    firstName = models.CharField(max_length=250, default='WAITING')
    lastName = models.CharField(max_length=250, default='WAITING')
    email = models.EmailField(max_length=250, unique=True)
    username = models.CharField(max_length=250)
    phone_number = models.CharField (max_length=100, null=True, blank=True)
    profImage = models.ImageField(upload_to='media/profilePict', blank=True)
    is_instructor=models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_admin=models.BooleanField(default=False)
    created_date= models.DateTimeField(auto_now_add=True)
    last_login=models.DateTimeField(auto_now=True)

    objects=AccountUserManager()

    USERNAME_FIELD='email'
    REQUIRED_FIELDS = ['username', 'firstName', 'lastName']

    def __str__(self):
        return self.email

    def has_perm(self,perm,obj=None):
        return self.is_admin

    def has_module_perms(self,add_label):
        return True

class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    courseOwner=models.ForeignKey(Account, on_delete=models.CASCADE,blank=True)
    title=models.CharField(max_length=50,blank=True)
    cusImage=models.ImageField(upload_to='media/material/courses', blank=True)
    description = models.TextField(max_length=50, blank=True)
    rating =models.FloatField(blank=True, null=True)
    numbStudent=models.IntegerField(default=0)
    beginner=models.BooleanField(default=False)
    intermediate=models.BooleanField(default=False)
    advance=models.BooleanField(default=False)
    is_removed=models.BooleanField(default=False)
    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)

    class Meta:
        ordering=['-created']

class Module(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, blank=True)
    specialization=models.CharField(max_length=200, blank=True)
    title = models.CharField(max_length=50, blank=True)
    description = models.TextField(max_length=50, blank=True)
    duration=models.PositiveIntegerField()
    lesson=models.CharField(max_length=50, blank=True)
    level=models.IntegerField(default=0)
    is_remove_allow_student=models.ManyToManyField(Account, blank=True)
    mdu_is_removed=models.BooleanField(default=False)
    mduImage = models.ImageField(upload_to='media/material/modules', blank=True)
    mduVideo=models.FileField(
        upload_to='media/material/modules/videos', blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'avi', 'wmv', 'flv', 'mkv'])]
    )
    mduDocs = models.FileField(
        upload_to='media/material/modules/Docs',blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc'])]
    )
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering=['-created']

class UserModuleProgress(models.Model):
    user = models.ForeignKey(Account, on_delete=models.CASCADE)
    course_content=models.ForeignKey(Course, on_delete=models.CASCADE, blank=True, null=True)
    module_content = models.ForeignKey(Module, on_delete=models.CASCADE)
    watched_seconds = models.FloatField(default=0)
    num_times_completed=models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    last_watched = models.DateTimeField(auto_now=True)  # track activity

    def __str__(self):
        return f"{self.user.username} - {self.module_content.title}"

class ModulePracticeExercise(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exs_owner= models.ForeignKey(Account, related_name="exs_by", on_delete=models.CASCADE, blank=True)
    exs_module=models.ForeignKey(Module, on_delete=models.CASCADE, blank=True)
    exs_question=models.TextField()
    exs_solution =models.TextField()
    exs_dift_level=models.IntegerField(default=1)
    is_removed=models.BooleanField(default=False)
    exs_created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=['-exs_created']

class InstructorNotice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_owner=models.ForeignKey(Account, related_name='c_owner', on_delete=models.CASCADE, blank=True)
    course=models.ForeignKey(Course,on_delete=models.CASCADE, blank=True)
    student=models.ForeignKey(Account,on_delete=models.CASCADE, blank=True)
    # Handling different module
    modl=models.ForeignKey(Module,on_delete=models.CASCADE, blank=True, null=True)
    # End of Handling different module
    comment = models.TextField(default='Some one Enroll..', blank=True)
    is_read=models.BooleanField(default=False)
    is_removed=models.BooleanField(default=False)
    for_course_start=models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=['-created']

# Considering Student
class StudentCourseEnroll(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student=models.ForeignKey(Account, on_delete=models.CASCADE, blank=True)
    stdCourse=models.ForeignKey(Course, on_delete=models.CASCADE ,blank=True)
    is_removed=models.BooleanField(default=False)
    created=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

class StudentNotice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course_owner=models.ForeignKey(Account, related_name='course_owner', on_delete=models.CASCADE, blank=True)
    course=models.ForeignKey(Course,on_delete=models.CASCADE, blank=True)
    student=models.ForeignKey(Account, related_name='receiver', on_delete=models.CASCADE, blank=True)
    note_module=models.ForeignKey(Module, on_delete=models.CASCADE, blank=True)
    comment=models.TextField(blank=True, null=True)
    is_removed=models.BooleanField(default=False)
    is_read=models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

# Both Instructors and Student
class RecentActivities(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ret_for =models.ForeignKey(Account, on_delete=models.CASCADE, blank=True)
    # Handling different module
    modl = models.ForeignKey(Module, on_delete=models.CASCADE, blank=True, null=True)
    # End of Handling different module
    ret_comment=models.TextField(blank=True, null=True)
    ret_act_for=models.CharField(max_length=50, default='WAITING')
    num_action=models.IntegerField(default=1)
    ret_created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=['-ret_created']

class Reviews(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    comment=models.CharField(max_length=800, blank=True, null=True)
    rev_by=models.ForeignKey(Account, on_delete=models.CASCADE, blank=True, null=True)
    rev_module=models.ForeignKey(Module, on_delete=models.CASCADE, blank=True)
    is_remove=models.BooleanField(default=False)
    rev_create=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=['-rev_create']


