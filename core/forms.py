from django import forms

from .models import Product, Post


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("title", "category", "price", "contact", "image_url", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "market-input"
            field.widget.attrs["placeholder"] = field.label
        # Allow blank or data-URL in addition to http(s) URLs
        self.fields["image_url"].required = False

    def clean_image_url(self):
        url = self.cleaned_data.get("image_url", "").strip()
        # Accept empty, http/https URLs, and data: URLs (from file upload)
        if url and not (url.startswith("http://") or url.startswith("https://") or url.startswith("data:")):
            raise forms.ValidationError("Please enter a valid image URL or upload a file.")
        return url


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = (
            "content",
            "post_type",
            "image",
            "image_url",
            "feeling_emoji",
            "feeling_label",
            "event_title",
            "event_date",
            "event_location",
            "audience",
        )
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4, "placeholder": "What's on your mind?"}),
            "event_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
