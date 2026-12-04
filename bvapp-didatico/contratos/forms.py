from django import forms
from django.core.validators import FileExtensionValidator


class ModeloForm(forms.Form):
    titulo = forms.CharField(label="Título")
    corpo = forms.CharField(
        label="Corpo do contrato",
        widget=forms.Textarea,
        strip=False,
        help_text="Campos disponíveis: {{nome_cooperado}}, {{cpf_cnpj}} e {{cotas}}.",
    )
    status = forms.ChoiceField(
        label="Status",
        choices=[("", "Selecione o status"), ("Ativo", "Ativo"), ("Inativo", "Inativo")],
    )


class GerarContratoForm(forms.Form):
    cooperado = forms.TypedChoiceField(label="Cooperado", coerce=int)
    modelo = forms.TypedChoiceField(label="Modelo", coerce=int)
    data_limite = forms.DateField(
        label="Data limite para assinatura",
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )


class EditarContratoForm(forms.Form):
    texto = forms.CharField(label="Texto do contrato", widget=forms.Textarea, strip=False)


class AntecedenciaForm(forms.Form):
    antecedencia_dias = forms.IntegerField(label="Antecedência em dias", min_value=0)


class AssinaturaForm(forms.Form):
    arquivo = forms.FileField(
        label="Contrato assinado (PDF, JPG ou PNG)",
        validators=[FileExtensionValidator(["pdf", "jpg", "png"])],
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.png"}),
    )
