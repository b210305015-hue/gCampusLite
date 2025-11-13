from django import template

register = template.Library()

@register.filter
def filter_submission(submissions, assignment):
    """Return the user's submission for a specific assignment."""
    return submissions.filter(assignment=assignment).first() if submissions else None

@register.filter
def completed_assignments(submissions, assignments):
    """Calculate the percentage of completed assignments."""
    if not assignments:
        return 0
    return (submissions.count() / assignments.count()) * 100