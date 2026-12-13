# CoreFetch

[English](README.md) · [متجر الويب](https://corefetch.siwane.xyz/) · [اقترح تطبيقاً](https://github.com/elhizazi1/CoreFetch-Community/issues/new?template=suggest.yml)

CoreFetch فهرس مجاني ومستقل لتطبيقات أندرويد التي تعمل مع [Shizuku](https://shizuku.rikka.app/). يُصنَّف كل تطبيق من ملف APK نفسه: يُفحص المانيفست والكود، ولا تُستخدم وسوم المستودعات إلا لاكتشاف المشاريع. يربط الفهرس بإصدار الناشر نفسه ولا يستضيف ملفات APK.

## محتويات المستودع

| الجزء | المكان | وظيفته |
| --- | --- | --- |
| بوت الفحص | `bot.py` و`*.py` و`ops/` | يكتشف المستودعات، ينزّل APK المستقر، يتحقق من التوقيع واستخدام Shizuku ويكتب الفهرس. |
| متجر الويب | `site/` | صفحات المتجر الثابتة (القائمة، التفاصيل، الاستخدام، من نحن، اتصل بنا، الخصوصية). |
| Worker | `cloudflare/` | يخدم الموقع، يراقب الإصدارات ويشغّل الفحص، ولوحة إشراف اختيارية. |
| أداة العقد | `tools/catalog_contract.py` | تقارن فهرسين وتفشل إذا فُقد مفتاح أو حقل. |
| الاختبارات | `tests/` | تعمل عند كل push. |

البيانات المنشورة في الفرع `shizuku-catalog-data` (تكتبها GitHub Actions فقط)، والكود في `main`.

## اقتراح تطبيق

افتح Issue في [CoreFetch-Community](https://github.com/elhizazi1/CoreFetch-Community). بعد موافقة المالك بالتعليق `/approve https://github.com/OWNER/REPO [mandatory|optional|secondary]` يفحصه البوت أولاً. وإذا حدّد المالك نوع الاعتماد يُسجَّل كمراجعة بشرية.

## التطوير

```bash
python -m pip install -r requirements.txt
COREFETCH_VERIFY_APK_SIGNATURE=0 python -m unittest discover -s tests -q
node --test tests/*.test.cjs cloudflare/worker/*.test.mjs
```

لا ترفع أي مفتاح أو ملف `.env` أو `.dev.vars` إلى المستودع. الأسرار مكانها GitHub Actions Secrets وCloudflare Worker Secrets فقط.
