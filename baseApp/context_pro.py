from .models import StudentNotice,InstructorNotice,UserModuleProgress

def getNotification(request):
    if request.user.is_authenticated:
        notice= InstructorNotice.objects.filter(course_owner=request.user, is_read=False)
        studentNot= StudentNotice.objects.filter(student=request.user, is_read=False)
        if notice:
            instructor = notice[0]
        else:
            instructor = None
        if studentNot:
            student = studentNot[0]
        else:
            student=None
        return dict(notice=notice, studentNot=studentNot, instructor=instructor, student=student)
    else:
        return dict(data=None)


