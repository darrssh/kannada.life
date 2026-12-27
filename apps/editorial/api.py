from rest_framework import permissions, serializers, viewsets

from apps.articles.models import Article, ArticleTranslation, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "slug", "name_kn", "name_en", "name_hi"]


class TranslationSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(source="article.category", slug_field="slug", read_only=True)
    topic = serializers.CharField(source="article.topic", read_only=True)
    is_job = serializers.BooleanField(source="article.is_job", read_only=True)

    class Meta:
        model = ArticleTranslation
        fields = [
            "id", "article", "topic", "category", "is_job", "language", "title", "slug",
            "summary", "status", "published_at", "last_verified_at", "job_last_date",
            "official_url", "updated_at",
        ]


class ArticleSerializer(serializers.ModelSerializer):
    translations = TranslationSerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = ["id", "category", "topic", "is_job", "tags", "translations", "created_at", "updated_at"]


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class TranslationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TranslationSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = ArticleTranslation.objects.select_related("article", "article__category").order_by("-updated_at")
        lang = self.request.query_params.get("lang")
        status = self.request.query_params.get("status")
        if lang:
            qs = qs.filter(language=lang)
        if status:
            qs = qs.filter(status=status)
        else:
            # Public API consumers get published only; staff see all via ?status=
            if not (self.request.user and self.request.user.is_staff):
                qs = qs.filter(status="published")
        return qs


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Article.objects.prefetch_related("translations").all()
    serializer_class = ArticleSerializer
    permission_classes = [permissions.AllowAny]
