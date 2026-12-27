from django import forms

from apps.articles.models import Article, ArticleTranslation, SourceReference


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["category", "author", "topic", "is_job", "tags"]


class TranslationForm(forms.ModelForm):
    class Meta:
        model = ArticleTranslation
        fields = [
            "language", "title", "slug", "summary", "meta_title", "meta_description",
            "body", "official_url", "official_label", "status", "publish_at",
            "next_review_at", "job_department", "job_posts", "job_qualification",
            "job_apply_start", "job_last_date", "job_exam_date",
        ]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 14}),
            "summary": forms.Textarea(attrs={"rows": 3}),
            "meta_description": forms.Textarea(attrs={"rows": 3}),
        }


class SourceForm(forms.ModelForm):
    class Meta:
        model = SourceReference
        fields = ["url", "publisher", "source_date", "notification_no"]


class ReviewForm(forms.Form):
    feedback = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
