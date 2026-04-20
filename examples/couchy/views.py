from werkzeug.exceptions import NotFound
from werkzeug.exceptions import TooManyRequests
from werkzeug.utils import redirect
from werkzeug.wrappers import Response

from .models import URL
from .utils import expose
from .utils import Pagination
from .utils import render_template
from .utils import sanitize_url
from .utils import url_for
from .utils import validate_url

# Simple in-memory rate limit tracker (per-session, reset on restart)
_submit_counts: dict[str, int] = {}
_MAX_SUBMITS_PER_IP = 50


@expose("/")
def new(request):
    error = url = ""
    if request.method == "POST":
        remote = request.remote_addr or "unknown"
        _submit_counts[remote] = _submit_counts.get(remote, 0) + 1
        if _submit_counts[remote] > _MAX_SUBMITS_PER_IP:
            raise TooManyRequests("Rate limit exceeded. Please try again later.")
        url = request.form.get("url")
        alias = request.form.get("alias")
        normalized = sanitize_url(url) if url else None
        if normalized is None:
            error = "I'm sorry but you cannot shorten this URL."
        elif alias:
            if len(alias) > 140:
                error = "Your alias is too long"
            elif "/" in alias:
                error = "Your alias might not include a slash"
            elif URL.load(alias):
                error = "The alias you have requested exists already"
        if not error:
            url = URL(
                target=normalized,
                public="private" not in request.form,
                shorty_id=alias if alias else None,
            )
            url.store()
            uid = url.id
            return redirect(url_for("display", uid=uid))
    return render_template("new.html", error=error, url=url)


@expose("/display/<uid>")
def display(request, uid):
    url = URL.load(uid)
    if not url:
        raise NotFound(f"No shortened URL found for identifier '{uid}'.")
    return render_template("display.html", url=url)


@expose("/u/<uid>")
def link(request, uid):
    url = URL.load(uid)
    if not url:
        raise NotFound(f"The short link '{uid}' does not exist.")
    return redirect(url.target, 301)


@expose("/list/", defaults={"page": 1})
@expose("/list/<int:page>")
def list(request, page):
    def wrap(doc):
        data = doc.value
        data["_id"] = doc.id
        return URL.wrap(data)

    code = """function(doc) { if (doc.public){ map([doc._id], doc); }}"""
    docResults = URL.query(code)
    results = [wrap(doc) for doc in docResults]
    pagination = Pagination(results, 1, page, "list")
    if pagination.page > 1 and not pagination.entries:
        raise NotFound(f"Page {page} is beyond the available results.")
    return render_template("list.html", pagination=pagination)


def not_found(request):
    return render_template("not_found.html")
