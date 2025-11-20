from django.shortcuts import render, redirect
from .models import Uzytkownik, Article, Course, Quizz
from .forms import ArticleForm, CourseForm, QuizzForm
from django.contrib.auth import login as auth_login, authenticate
from django.contrib import messages

def login(request):
    if request.method == "POST":
        if "registering" in request.POST:

            email_input = request.POST.get("input-username")
            password_input = request.POST.get("input-password")
            password2_input = request.POST.get("input-repeat-password")
            

            if(not email_input or not password_input or not password2_input):
                messages.error(request, "Fill all fields")
                raise Exception("Not all requiered fields are filled")

            if(password_input != password2_input): 
                messages.error(request, "Passwords dont match")
                raise Exception("Passwords dont match")
            try:
                user = Uzytkownik.objects.create_user(email = email_input, password = password_input)
                auth_login(request, user=user)
                
                return redirect("home")
            except Exception as e:
                messages.info(request, f"Error: {e}")

        if "logging" in request.POST:
            email = request.POST.get("email")
            password = request.POST.get("password")
            try:
                user = authenticate(request, email=email, password=password)

                if not user:
                    messages.error(request, "User not found. womp womp ")
                    raise Exception("User not found")
                
                auth_login(request, user)
                return redirect("home")

            except Exception as e:
                    messages.error(request, f"Error: {e}")
                    print(e)
                    return redirect("login")
                

    return render(request, "login.html")

def home(request):
    request.session["current_count"] = 1
    #request.session["images"] = []
    request.session["header_list"] = ""
    request.session["content_list"] = ""
    request.session["title"] = ""

    return render(request, "home.html")

def item_view(request):
    return render(request, "item_view.html")


def create_item(request, type):
    if type == "article":
        if request.method == "GET":
            form = ArticleForm()
            current_count = request.session.get("current_count", 1)
            header_list = request.session.get("header_list", [])
            content_list = request.session.get("content_list", [])
            
            # Zachowaj dane formularza jeśli są w sesji
            if 'form_data' in request.session:
                form = ArticleForm(request.session['form_data'])
            
            context = { 
                "type" : type,
                "form": form,
                "current_count" : current_count,
                "header_count" : list(range(current_count)),
                "header_list" : header_list,
                "content_list" : content_list,
            }
            return render(request, "create_item.html", context)

        elif request.method == "POST":
            if "add_new_section" in request.POST:
                form = ArticleForm(request.POST)
                # Zapisz dane formularza w sesji
                request.session['form_data'] = request.POST.dict()
                
                header_list = []
                content_list = []

                for i in range(request.session.get("current_count", 1)):
                    header = request.POST.get("header_" + str(i), "").strip()
                    content = request.POST.get("content_" + str(i), "").strip()
                    if header:  # Tylko dodaj jeśli nie jest pusty
                        header_list.append(header)
                        content_list.append(content)

                request.session["header_list"] = header_list
                request.session["content_list"] = content_list
                request.session["current_count"] = int(request.session.get("current_count", 1)) + 1

                return redirect("create_item", type=type)
            
            if "saveAll" in request.POST:
                form = ArticleForm(request.POST)
                
                if form.is_valid():
                    headers = []
                    contents = []
                    current_count = int(request.session.get("current_count", 1))

                    for index in range(current_count):
                        header = request.POST.get("header_" + str(index), "").strip()
                        content = request.POST.get("content_" + str(index), "").strip()
                        if header and content:  # Tylko dodaj sekcje z zawartością
                            headers.append(header)
                            contents.append(content)

                    try:
                        article = Article.objects.create(
                            title=form.cleaned_data['title'],
                            content=form.cleaned_data.get('content', ''),
                            wholeContent={
                                "headers": headers,
                                "contents": contents
                            },
                            category=form.cleaned_data['category']
                        )
                        # Wyczyść sesję po zapisaniu
                        request.session.pop('form_data', None)
                        request.session['current_count'] = 1
                        request.session['header_list'] = []
                        request.session['content_list'] = []
                        
                        messages.success(request, f"Article '{article.title}' created successfully!")
                        return redirect("home")
                    except Exception as e:
                        messages.error(request, f"Error creating article: {e}")
                        print(f"Error message: {e}")
                else:
                    # Jeśli formularz nie jest prawidłowy, zapisz dane w sesji
                    request.session['form_data'] = request.POST.dict()
                    messages.error(request, "Please correct the errors below.")
                
                return redirect("create_item", type=type)

            # Obsługa usuwania sekcji
            for key in request.POST:
                if key.startswith("delete_section_"):
                    remove_index = int(key.split("_")[-1])
                    
                    # Zapisz dane formularza
                    request.session['form_data'] = request.POST.dict()

                    headers = []
                    contents = []
                    current_count = int(request.session.get("current_count", 1))

                    for index in range(current_count):
                        if index != remove_index:
                            header = request.POST.get("header_" + str(index), "").strip()
                            content = request.POST.get("content_" + str(index), "").strip()
                            headers.append(header)
                            contents.append(content)

                    request.session["header_list"] = headers
                    request.session["content_list"] = contents
                    request.session["current_count"] = max(1, current_count - 1)

                    return redirect("create_item", type=type)
    elif type == 'course':
        if request.method == "GET":
            form = CourseForm()
            return render(request, "create_item.html", {"type": type, "form": form})

        if request.method == "POST":
            form = CourseForm(request.POST)
            
            if form.is_valid():
                try:
                    course = form.save()
                    messages.success(request, f"Course '{course.title}' created successfully!")
                    return redirect("home")
                except Exception as e:
                    messages.error(request, f"Error creating course: {e}")
                    print(e)
            else:
                messages.error(request, "Please correct the errors below.")
            
            return render(request, "create_item.html", {"type": type, "form": form})

    else:  # quiz
        if request.method == "GET":
            form = QuizzForm()
            return render(request, "create_item.html", {"type": type, "form": form})

        if request.method == "POST":
            form = QuizzForm(request.POST)
            
            if form.is_valid():
                try:
                    quizz = form.save()
                    messages.success(request, f"Quiz '{quizz.title}' created successfully!")
                    return redirect("home")
                except Exception as e:
                    messages.error(request, f"Error creating quiz: {e}")
                    print(e)
            else:
                messages.error(request, "Please correct the errors below.")
            
            return render(request, "create_item.html", {"type": type, "form": form})


            
def available_articles(request, category):
    articles = Article.objects.filter(category=category)
    return render(request, "articles.html", {"articles": articles})

def available_courses(request, category):
    courses = Course.objects.filter(category=category)
    return render(request, "courses.html", {"courses" : courses})

def available_quizzes(request, category):
    quizz = Quizz.objects.filter(category=category)
    return render(request, "quizzes.html", {"quizzes" : quizz})

def search_item(request):
    pass

def profile(request):
    profile_data = Uzytkownik.objects.first()
    return render(request, "profile.html", {"profile_data" : profile_data})