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
