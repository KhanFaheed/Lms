from django.views.generic import TemplateView


FEATURED_COURSES = [
    {
        "slug": "spoken-english-foundations",
        "title": "Spoken English Foundations",
        "blurb": "Everyday conversations, clear pronunciation, and the confidence to speak up.",
        "level": "Beginner",
        "lessons": 24,
        "duration": "6 weeks",
        "instructor": "Sara Malik",
        "price": "₹1,999",
        "accent": "brand",
        "initial": "S",
    },
    {
        "slug": "grammar-that-sticks",
        "title": "Grammar That Sticks",
        "blurb": "Rules made memorable — with drills that actually stay with you.",
        "level": "Beginner",
        "lessons": 18,
        "duration": "4 weeks",
        "instructor": "Imran Qureshi",
        "price": "₹1,499",
        "accent": "ink",
        "initial": "G",
    },
    {
        "slug": "business-english-essentials",
        "title": "Business English Essentials",
        "blurb": "Emails, meetings, and presentations that sound professional.",
        "level": "Intermediate",
        "lessons": 20,
        "duration": "5 weeks",
        "instructor": "Nadia Khan",
        "price": "₹2,499",
        "accent": "deep",
        "initial": "B",
    },
    {
        "slug": "ielts-writing-mastery",
        "title": "IELTS Writing Mastery",
        "blurb": "Task 1 & 2 structures, scoring tips, and timed practice essays.",
        "level": "Exam prep",
        "lessons": 16,
        "duration": "4 weeks",
        "instructor": "James Cole",
        "price": "₹2,999",
        "accent": "amber",
        "initial": "I",
    },
    {
        "slug": "listening-lab",
        "title": "Listening Lab",
        "blurb": "Train your ear for accents, speed, and real-world audio.",
        "level": "Intermediate",
        "lessons": 22,
        "duration": "5 weeks",
        "instructor": "Ayesha Riaz",
        "price": "₹1,799",
        "accent": "brand",
        "initial": "L",
    },
    {
        "slug": "pronunciation-clinic",
        "title": "Pronunciation Clinic",
        "blurb": "Sounds, stress, and rhythm — so people understand you first time.",
        "level": "All levels",
        "lessons": 14,
        "duration": "3 weeks",
        "instructor": "Omar Farooq",
        "price": "₹1,299",
        "accent": "ink",
        "initial": "P",
    },
]

HOW_IT_WORKS = [
    {
        "step": "01",
        "title": "Watch lectures",
        "description": "Stream recorded lessons anytime — pause, rewind, and learn at your pace.",
    },
    {
        "step": "02",
        "title": "Study the notes",
        "description": "Download clear notes that reinforce every lecture with examples and drills.",
    },
    {
        "step": "03",
        "title": "Take the tests",
        "description": "Check your progress with graded quizzes and practice exams after each module.",
    },
]

LEARNING_PATHS = [
    {
        "slug": "beginner",
        "title": "Beginner",
        "description": "Build confidence with everyday vocabulary, simple grammar, and clear pronunciation.",
        "courses_count": 4,
        "duration": "10 weeks",
        "outcome": "Hold a basic conversation",
    },
    {
        "slug": "intermediate",
        "title": "Intermediate",
        "description": "Level up fluency for work, study, and real conversations with structured practice.",
        "courses_count": 5,
        "duration": "12 weeks",
        "outcome": "Speak with clarity at work",
    },
    {
        "slug": "exam-prep",
        "title": "Exam prep",
        "description": "Focused drills for IELTS and similar exams — writing, listening, and timed tests.",
        "courses_count": 3,
        "duration": "8 weeks",
        "outcome": "Walk into the exam ready",
    },
]


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_courses"] = FEATURED_COURSES
        context["featured_primary"] = FEATURED_COURSES[0]
        context["featured_rest"] = FEATURED_COURSES[1:]
        context["how_it_works"] = HOW_IT_WORKS
        context["learning_paths"] = LEARNING_PATHS
        return context
