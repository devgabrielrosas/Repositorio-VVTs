from django import forms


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
