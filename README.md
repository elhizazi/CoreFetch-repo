# CoreFetch

مستودع واحد: **بوت الفحص + فهرس التطبيقات + Worker ديال Cloudflare**. كل شيء كيتدار من GitHub Actions، وCloudflare كينشر الفهرس فصفحة الويب والتطبيق.

> هاد النسخة للتجربة **بجانب** المتجر الحالي. ما كتمس لا `corefetch.siwane.xyz` ولا المستودع القديم. الفهرس الجديد خاصو يعدي من المقارنة قبل ما تبدل الرابط فالتطبيق.

## كيفاش كيخدم
```
GitHub Actions (هاد المستودع)                 Cloudflare Worker + D1
 ├─ فحص كامل (كل 6 ساعات)      ──▶  فرع البيانات shizuku-catalog-data  ──▶  /catalog.json  ──▶  الموقع والتطبيق
 ├─ فحص الإصدارات الجديدة  ◀── Worker (كل دقيقة، D1 كيحفظ الطابور)
 └─ فحص التطبيقات الجديدة  ◀── Worker
```
- الفرع `main`: الكود. الفرع `shizuku-catalog-data`: **البيانات** (كتكتبو الـ Actions بوحدها، ما تلمسوش).
- Cloudflare كينشر من الفرع `shizuku-catalog-data`.

## الخطوات (بالترتيب)

**1. GitHub: ارفع الكود.** صاوب مستودع جديد، دير `git push` للفرع `main`. بعدها شوف أن workflow **Bot tests** خدام.

**2. GitHub: الأسرار والمتغيرات.** عمر `SECRETS.template.txt` وحطها فـ **Settings ← Secrets and variables ← Actions** (الأسرار فـ Secrets والباقي فـ Variables). ما ديرش `COREFETCH_WRITES=true` حتى تكمل الخطوة 3.

**3. Cloudflare: قاعدة D1.** **Storage & databases ← D1 ← Create database**، سميها مثلا `corefetch-test-db`. انسخ **Database ID** وحطو فـ `COREFETCH_D1_ID`.
(اختياري: لوحة الإدارة والتعليقات كتحتاج جداول، شغل فـ **Console** محتوى `cloudflare/worker/moderation.sql`.)

**4. GitHub: نسخ البيانات الحالية (مرة وحدة).** بدون هادي ما كاين فهرس. حط `COREFETCH_SEED_REPOSITORY` و`COREFETCH_SEED_TOKEN`، ومن **Actions ← Seed data ← Run workflow**. كيدير فرع `shizuku-catalog-data` من نسخة المستودع القديم، وما كيمسحش والو فالقديم، وكيرفض إلا كان الفرع موجود.

**5. GitHub: جهز ملفات Cloudflare.** دير `COREFETCH_WRITES=true`، ومن **Actions ← CoreFetch Storefront ← Run workflow**. كيكتب `wrangler.jsonc` وملفات الـ Worker فـ `shizuku-catalog-data`.

**6. Cloudflare: اربط الـ Worker.** **Workers & Pages ← Create ← Import a repository**: اختار هاد المستودع، **Production branch = `shizuku-catalog-data`**، الاسم نفس `COREFETCH_WORKER_NAME`. من بعد **Settings ← Variables and Secrets** زيد `COREFETCH_GITHUB_TOKEN`.

**7. جرب الموقع.** حل `https://<اسم-الWorker>.<حسابك>.workers.dev`. خاصك تشوف المتجر.

**8. قارن بالفهرس القديم.** **Actions ← Compare catalogs ← Run workflow**، وحط فـ `new_url`:
`https://<اسم-الWorker>.<حسابك>.workers.dev/catalog.json`.
النتيجة **PASS** = نفس الحقول والأنواع، وما ضاع حتى تطبيق. **FAIL** = ما تبدلش الرابط فالتطبيق.

**9. شغل الفحص.** `COREFETCH_FULL_SCAN_SCHEDULE=true`، ومن **Actions ← CoreFetch catalog batches ← Run workflow**: `trigger_source=full-scan`، `publish_full_scan` **مطفي** (معاينة فقط)، وشوف الملخص. إلا سلات مزيان عاودو بـ `publish_full_scan` مفعل.

**10. التشغيل التلقائي.** أولاً حط `COREFETCH_CRONS` = `on` (خاص مكان فاضي في حد 5 cron ديال Cloudflare Free، ولا خطة Paid). حول `COREFETCH_DISCOVERY_MODE` و`COREFETCH_FAST_RELEASE_MODE` من `observe` لـ `live`، ومن بعد دير push ولا شغل **CoreFetch Storefront** مرة أخرى باش تتحدث.

**11. التطبيق.** غير ملي تعدي المقارنة وتجربو فنسخة **تجريبية** من التطبيق، بدل الرابط فالنسخة الحقيقية.

## ضمانات
- الفهرس الجديد **ما كيحيد حتى تطبيق** منشور. فحص ناقص بزاف (أقل من نصف التطبيقات) كيتم رفضو.
- تطبيق ما كيتبدلش إلا إلا كان نفس **توقيع** APK، و`versionCode` ماشي أقل.
- الحقول `package`, `repository`, `versionCode`, `apk`... **ما كتبدلش أسماؤها**؛ أداة `tools/catalog_contract.py` هي الحكم.
- الـ Worker منسوخ **كما هو** من النسخة المنشورة حاليا عندك، ما بدلت فيه والو.

## مشاكل معروفة
- ما كاينش فحص Google Play. كاين غير ما كان فالفهرس (تطبيق يدوي + روابط مراجعة).
- فحص F-Droid وIzzy يكون جزء من الفحص الكامل، وأول تشغيل كيتطلب وقت.
