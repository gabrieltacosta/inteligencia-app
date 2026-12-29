from django.db import models
from django.template.defaultfilters import truncatechars
from core.utils import generate_cuid, validar_re, get_policial_upload_image_path, compress_and_convert_to_webp


class PostGrad(models.Model):
    title = models.CharField(max_length=10, verbose_name="Posto/Graduação")

    class Meta:
        ordering = ["id"]
        verbose_name = "Post/Grad"
        verbose_name_plural = "Post/Grad"

    def __str__(self):
        return self.title


class PlanoChamada(models.Model):

    UF_CHOICES = (
        ("SP", "São Paulo"),
        ("AC", "Acre"),
        ("AL", "Alagoas"),
        ("AP", "Amapá"),
        ("AM", "Amazonas"),
        ("BA", "Bahia"),
        ("CE", "Ceará"),
        ("DF", "Distrito Federal"),
        ("ES", "Espírito Santo"),
        ("GO", "Goiás"),
        ("MA", "Maranhão"),
        ("MT", "Mato Grosso	"),
        ("MS", "Mato Grosso do Sul"),
        ("MG", "Minas Gerais	"),
        ("PA", "Pará"),
        ("PB", "Paraíba"),
        ("PR", "Paraná"),
        ("PE", "Pernambuco"),
        ("PI", "Piauí"),
        ("RJ", "Rio de Janeiro"),
        ("RN", "Rio Grande do Norte"),
        ("RS", "Rio Grande do Sul"),
        ("RO", "Rondônia"),
        ("RR", "Roraima"),
        ("SC", "Santa Catarina"),
        ("SE", "Sergipe"),
        ("TO", "Tocantins"),
    )

    SUBUNIDADE_CHOICES = (
        ("EM", "Estado Maior"),
        ("1CIA", "1ª Cia"),
        ("2CIA", "2ª Cia"),
        ("3CIA", "3ª Cia"),
        ("4CIA", "4ª Cia"),
        ("OUTRA", "Outra"),
    )

    SITUACA0_CHOICES = (
        ("ATIVO", "Ativo"),
        ("INATIVO", "Inativo"),
        ("LSV", "L.S.V."),
        ("LTS", "L.T.S."),
        ("AGREGADO", "Agregado"),
        ("INCAPFISICA", "Incapacidade Física")
    )

    id = models.CharField(primary_key=True, default=generate_cuid, editable=False, max_length=50)
    post_grad = models.ForeignKey(PostGrad, on_delete=models.PROTECT, verbose_name="Post/Grad")
    re =models.CharField(max_length=9, unique=True, null=False, blank=False, verbose_name="R.E.", validators=[validar_re])
    nome_guerra = models.CharField(max_length=50, verbose_name="Nome de Guerra")
    nome_completo = models.CharField(max_length=100, verbose_name="Nome Completo")
    subunidade = models.CharField(max_length=5, choices=SUBUNIDADE_CHOICES, verbose_name="Subunidade")
    situacao = models.CharField(max_length=50, choices=SITUACA0_CHOICES, blank=True, null=True, verbose_name="Situação")
    logradouro = models.CharField(max_length=100, verbose_name="Logradouro")
    numero = models.IntegerField(verbose_name="Número")
    complemento = models.CharField(max_length=100, null=True, blank=True, verbose_name="Complemento")
    bairro = models.CharField(max_length=100, verbose_name="Bairro")
    municipio = models.CharField(max_length=100, verbose_name="Município")
    uf = models.CharField(max_length=2, choices=UF_CHOICES ,verbose_name="UF")
    celulares = models.CharField(max_length=100, verbose_name="Celulares")
    telefone = models.CharField(max_length=50, null=True, blank=True, verbose_name="Telefone Residencial")
    recado = models.CharField(max_length=100, null=True, blank=True, verbose_name="Telefones para Recado")
    imagem = models.ImageField(upload_to=get_policial_upload_image_path, null=True, blank=True, verbose_name="Foto")
    observacao = models.TextField(blank=True, null=True, verbose_name="Observações")

    created_at = models.DateField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateField(auto_now=True, verbose_name="Atualizado em")

    class Meta():
        ordering = ["post_grad__id"]
        verbose_name = "Plano de Chamada"
        verbose_name_plural = "Plano de Chamada"

    def __str__(self):
        return f"{self.post_grad} {self.re} {self.nome_guerra}"

    def save(self, *args, **kwargs):
        campos_maiusculos = [
            're',
            'nome_guerra',
            'nome_completo',
            'logradouro',
            'complemento',
            'bairro',
            'municipio',
            'observacao',
        ]

        for campo in campos_maiusculos:
            valor = getattr(self, campo, None)
            if valor and isinstance(valor, str):
                setattr(self, campo, valor.strip().upper())

        if self.imagem and not self.imagem.name.endswith('.webp'):
            compress_and_convert_to_webp(self.imagem, max_width=400, quality=85, is_avatar=False)

        super().save(*args, **kwargs)




class ConstaQue(models.Model):
    SUBUNIDADE_CHOICES = (
        ("EM", "Estado Maior"),
        ("1CIA", "1ª Cia"),
        ("2CIA", "2ª Cia"),
        ("3CIA", "3ª Cia"),
        ("4CIA", "4ª Cia"),
        ("OUTRA", "Outra"),
    )

    CONDUTA_CHOICES = (
        ("SN", "Sem Novidade"),
        ("CN", "Com Novidade"),
        ("PN", "Possível Novidade"),
        ("OT", "Outros")
    )

    id = models.CharField(primary_key=True, default=generate_cuid, editable=False, max_length=50)
    policial = models.OneToOneField(
        PlanoChamada,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="consta_que",
        verbose_name="Policial (Plano de Chamada)"
    )

    post_grad = models.ForeignKey(PostGrad, on_delete=models.PROTECT, verbose_name="Post/Grad")
    re = models.CharField(max_length=9, unique=True, validators=[validar_re], verbose_name="R.E.")
    nome_guerra = models.CharField(max_length=50, verbose_name="Nome de Guerra")
    nome_completo = models.CharField(max_length=100, verbose_name="Nome Completo")
    subunidade = models.CharField(max_length=5, choices=SUBUNIDADE_CHOICES, blank=True, null=True, verbose_name="Subunidade")
    imagem = models.ImageField(upload_to=get_policial_upload_image_path, null=True, blank=True, verbose_name="Foto")


    conduta = models.CharField(max_length=2, choices=CONDUTA_CHOICES, default= "SN", blank=True, null=True, verbose_name="Conduta")
    consulta = models.TextField(blank=True, null=True, verbose_name="Consulta")
    p2 = models.TextField(blank=True, null=True, verbose_name="P2")
    jd = models.TextField(blank=True, null=True, verbose_name="JD")
    observacao = models.TextField(blank=True, null=True, verbose_name="Observações")

    incluir_plano_chamada = models.BooleanField(
        default=False,
        verbose_name="Incluir no Plano de Chamada",
        help_text="Marque para criar automaticamente um registro vinculado no Plano de Chamada."
    )

    created_at = models.DateField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateField(auto_now=True, verbose_name="Atualizado em")

    def __str__(self):
        return f"{self.post_grad} {self.re} {self.nome_guerra}"

    @property
    def ativo_na_unidade(self):
        return self.policial is not None

    def _resumo_campo(self, valor, limite=30):
        if not valor or str(valor).strip().lower() == 'none':
            return "-"
        return truncatechars(str(valor).strip(), limite)

    @property
    def consulta_resumo(self):
        return self._resumo_campo(self.consulta)

    @property
    def p2_resumo(self):
        return self._resumo_campo(self.p2)

    @property
    def jd_resumo(self):
        return self._resumo_campo(self.jd)

    @property
    def observacao_resumo(self):
        return self._resumo_campo(self.observacao)

    class Meta:
        ordering = ["post_grad__id"]
        verbose_name = "Consta Que"
        verbose_name_plural = "Consta Que"


    def save(self, *args, **kwargs):
        campos_maiusculos = [
            're',
            'nome_guerra',
            'nome_completo',
            # Adicione 'consulta', 'p2', 'jd', 'observacao' aqui se também quiser esses em caixa alta
        ]

        for campo in campos_maiusculos:
            valor = getattr(self, campo, None)
            if valor and isinstance(valor, str):
                setattr(self, campo, valor.strip().upper())

        if self.imagem and not self.imagem.name.endswith('.webp'):
            compress_and_convert_to_webp(self.imagem, max_width=400, quality=85, is_avatar=False)

        super().save(*args, **kwargs)


class ControleLetalidade(models.Model):

    MODALIDADE_CHOICES = (
        ("RP", "Radiopatrulhamento"),
        ("FT", "Força Tática"),
        ("ROCAM", "ROCAM"),
        ("TRANSITO", "Trânsito"),
        ("PRV", "Policiamento Rodoviário"),
        ("RESERVADO", "Reservado"),
        ("OUTRA", "Outra"),
    )

    NATUREZA_CHOICES = (
        ("MDIP", "Morte Decorrente de Intervenção Policial - MDIP"),
        ("LCDIP", "Lesão Corporal Decorrente de Intervenção Policial - LCDIP"),
        ("OUTRA", "Outra"),
    )
    
    id = models.CharField(primary_key=True, default=generate_cuid, editable=False, max_length=50)
    policial = models.ForeignKey(
        PlanoChamada,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="controles_letalidade",
        verbose_name="Policial (Plano de Chamada)",
    )
    post_grad = models.ForeignKey(PostGrad, on_delete=models.PROTECT, verbose_name="Post/Grad")
    re = models.CharField(max_length=9, validators=[validar_re], verbose_name="R.E.")
    nome_guerra = models.CharField(max_length=50, verbose_name="Nome de Guerra")
    nome_completo = models.CharField(max_length=100, verbose_name="Nome Completo")
    subunidade = models.CharField(
        max_length=5,
        choices=PlanoChamada.SUBUNIDADE_CHOICES,
        blank=True,
        null=True,
        verbose_name="Subunidade",
    )
    imagem = models.ImageField(
        upload_to=get_policial_upload_image_path,
        null=True,
        blank=True,
        verbose_name="Foto",
    )

    # 5) a 15) Campos específicos da ocorrência
    data_ocorrencia = models.DateField(verbose_name="Data da Ocorrência")
    opm_fato = models.CharField(max_length=120, verbose_name="OPM do Fato")
    modalidade_policiamento = models.CharField(
        max_length=30,
        choices=MODALIDADE_CHOICES,
        blank=True,
        null=True,
        verbose_name="Modalidade de Policiamento",
    )
    funcao_na_data = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Função que Ocupava na Data da Ocorrência",
    )
    bopm = models.CharField(max_length=60, blank=True, null=True, verbose_name="BOPM")
    bopc = models.CharField(max_length=60, blank=True, null=True, verbose_name="BOPC")
    procedimentos_internos = models.TextField(blank=True, null=True, verbose_name="Procedimentos Internos")
    natureza = models.CharField(max_length=100, choices=NATUREZA_CHOICES, verbose_name="Natureza")
    disparos_policial = models.PositiveIntegerField(default=0, verbose_name="Disparos Efetuados pelo Policial")
    disparos_infrator = models.PositiveIntegerField(default=0, verbose_name="Disparos Efetuados pelo Infrator")
    pm_envolvido = models.TextField(
        blank=True,
        null=True,
        verbose_name="PM Envolvido na Ocorrência – Posto/RE/Nome",
    )
    observacao = models.TextField(blank=True, null=True, verbose_name="Observações")

    incluir_plano_chamada = models.BooleanField(
        default=False,
        verbose_name="Incluir no Plano de Chamada",
        help_text="Marque para criar automaticamente um registro vinculado no Plano de Chamada."
    )

    created_at = models.DateField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateField(auto_now=True, verbose_name="Atualizado em")

    @property
    def observacao_resumo(self):
        return self._resumo_campo(self.observacao)

    class Meta:
        ordering = ["-data_ocorrencia", "post_grad__id"]
        verbose_name = "Controle de Letalidade"
        verbose_name_plural = "Controles de Letalidade"

    def __str__(self):
        return f"{self.post_grad} {self.re} {self.nome_guerra}"

    def save(self, *args, **kwargs):
        campos_maiusculos = [
            "re",
            "nome_guerra",
            "nome_completo",
            "opm_fato",
            "funcao_na_data",
            "bopm",
            "bopc",
            "natureza",
        ]
        for campo in campos_maiusculos:
            valor = getattr(self, campo, None)
            if valor and isinstance(valor, str):
                setattr(self, campo, valor.strip().upper())

        if self.imagem and not self.imagem.name.endswith(".webp"):
            compress_and_convert_to_webp(self.imagem, max_width=400, quality=85, is_avatar=False)

        super().save(*args, **kwargs)
