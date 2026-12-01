from django import forms


class MessageForm(forms.Form):
    text = forms.CharField(
        label="Сообщение",
        max_length=3000,
        widget=forms.Textarea(attrs={"rows": 4}),
    )


class ConversationForm(MessageForm):
    subject = forms.CharField(label="Тема обращения", max_length=100)
    field_order = ["subject", "text"]
