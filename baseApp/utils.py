from .models import UserModuleProgress, StudentNotice,InstructorNotice



def update_watch_progress(request, user, module_content, watched_seconds):
    progress, created = UserModuleProgress.objects.get_or_create(
        user=user, course_content=module_content.course,
        module_content=module_content
    )

    progress.watched_seconds = watched_seconds

    # If user reaches 90% of the video, mark as completed
    if watched_seconds >= (module_content.duration * 0.9):
        progress.is_completed = True
        prog_count = progress.num_times_completed
        if prog_count == 0:
            if module_content.course.courseOwner != request.user:
                StudentNotice.objects.create(
                    course_owner=module_content.course.courseOwner, course=module_content.course,
                    student=request.user, note_module=module_content,
                    comment=f'🎉🎉Congratulation 🎉🎉 You Just Completed "{module_content.title}" module..'
                )
                InstructorNotice.objects.create(
                    course_owner=module_content.course.courseOwner,
                    course=module_content.course,
                    student=request.user,
                    comment=f'{request.user.firstName} {request.user.lastName} just Completed "{module_content.title}" module..'
                )
                progress.num_times_completed += 1
    progress.save()
    return progress




