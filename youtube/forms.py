from django import forms

class YoutubeForm(forms.Form):
    url = forms.URLField(label='YouTube URL', widget=forms.URLInput(attrs={
        'placeholder': 'Paste YouTube link here...',
        'class': 'input-url'
    })) 