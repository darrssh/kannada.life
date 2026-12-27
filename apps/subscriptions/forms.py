from django import forms


class SubscribeForm(forms.Form):
    email = forms.EmailField(required=True)
    language = forms.ChoiceField(choices=[("kn", "ಕನ್ನಡ"), ("en", "English"), ("hi", "हिन्दी")], required=False)
    topic_slug = forms.CharField(required=False, widget=forms.HiddenInput)
