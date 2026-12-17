"""
All bot-facing UI strings live here, keyed by short identifiers.
Supported UI languages: 'uz' (Uzbek), 'ru' (Russian), 'en' (English).

Usage:
    from bot.translations import t
    t("welcome", lang="uz")
"""

TRANSLATIONS = {
    "choose_ui_language": {
        "uz": "👋 Assalomu alaykum!\nBotdan foydalanish uchun tilni tanlang:",
        "ru": "👋 Здравствуйте!\nВыберите язык, на котором вам удобно пользоваться ботом:",
        "en": "👋 Hey there!\nPick the language you'd like to use the bot in:",
    },
    "welcome": {
        "uz": "🎉 Xush kelibsiz, LingoMatch oilasiga!\n\nBiz siz uchun mukammal til partnerini topamiz 🤝\nBir necha oddiy savollarga javob bering ⏱",
        "ru": "🎉 Добро пожаловать в LingoMatch!\n\nДавайте подберём для вас идеального языкового партнёра 🤝\nОтветьте на пару простых вопросов — это займёт всего минуту ⏱",
        "en": "🎉 Welcome to LingoMatch!\n\nLet's find you the perfect language exchange partner 🤝\nJust answer a few quick questions — it'll take about a minute ⏱",
    },
    "ask_native_language": {
        "uz": "🗣 1-qadam: Sizning ona tilingiz qaysi? Bu o'zingizning tilingiz, o'rganayotgan til emas. \n\nBu bizga sizni to'g'ri partner bilan bog'lashga yordam beradi.",
        "ru": "🗣 Шаг 1: Какой язык для вас родной?\n\nЭто поможет нам подобрать вам подходящего собеседника.",
        "en": "🗣 Step 1: What's your native language?\n\nThis helps us match you with the right partner.",
    },
    "ask_learning_language": {
        "uz": "📚 2-qadam: Qaysi tilni o'rganmoqchisiz?\n\nShu tilda gaplashadigan partner topamiz 🌍",
        "ru": "📚 Шаг 2: Какой язык вы хотите изучать?\n\nМы найдём вам собеседника, говорящего на этом языке 🌍",
        "en": "📚 Step 2: Which language do you want to learn?\n\nWe'll find you a partner who speaks it 🌍",
    },
    "ask_level": {
        "uz": "📈 3-qadam: Til darajangiz qanday?\n\nBu partneringiz bilan qulay muloqot qilishga yordam beradi.",
        "ru": "📈 Шаг 3: Какой у вас уровень языка?\n\nЭто поможет вам комфортно общаться с партнёром.",
        "en": "📈 Step 3: What's your language level?\n\nThis helps make conversations comfortable for both of you.",
    },
    "ask_gender": {
        "uz": "🧑‍🤝‍🧑 4-qadam: Jinsingizni tanlang.\n\nBu ma'lumot faqat moslashtirish uchun ishlatiladi.",
        "ru": "🧑‍🤝‍🧑 Шаг 4: Укажите ваш пол.\n\nЭта информация используется только для подбора партнёра.",
        "en": "🧑‍🤝‍🧑 Step 4: What's your gender?\n\nThis is only used to help with matching.",
    },
    "ask_interests": {
        "uz": "🎯 5-qadam: Qiziqishlaringizni tanlang (maksimum 5 ta).\n\nUmumiy qiziqishlar suhbatni yanada qiziqarli qiladi! ✨",
        "ru": "🎯 Шаг 5: Выберите ваши интересы (максимум 5).\n\nОбщие интересы делают беседу интереснее! ✨",
        "en": "🎯 Step 5: Pick your interests (up to 5).\n\nShared interests make conversations way more fun! ✨",
    },
    "interests_saved": {
        "uz": "✅ Ajoyib! Profilingiz muvaffaqiyatli saqlandi.\n\nEndi partner topishni boshlashingiz mumkin 🚀",
        "ru": "✅ Отлично! Ваш профиль успешно сохранён.\n\nТеперь вы можете начать искать партнёра 🚀",
        "en": "✅ Awesome! Your profile has been saved.\n\nYou're all set to start finding a partner 🚀",
    },
    "done_button": {
        "uz": "✅ Tayyor",
        "ru": "✅ Готово",
        "en": "✅ Done",
    },
    "main_menu": {
        "uz": "🏠 Asosiy menyu\n\nQuyidagilardan birini tanlang:",
        "ru": "🏠 Главное меню\n\nВыберите один из пунктов:",
        "en": "🏠 Main menu\n\nChoose an option below:",
    },
    "menu_find_partner": {
        "uz": "🔍 Partner topish",
        "ru": "🔍 Найти партнёра",
        "en": "🔍 Find Partner",
    },
    "menu_profile": {
        "uz": "👤 Mening profilim",
        "ru": "👤 Мой профиль",
        "en": "👤 My Profile",
    },
    "menu_invite": {
        "uz": "🚀 Do'stlarni taklif qilish",
        "ru": "🚀 Пригласить друзей",
        "en": "🚀 Invite Friends",
    },
    "menu_premium": {
        "uz": "⭐ Premium",
        "ru": "⭐ Премиум",
        "en": "⭐ Premium",
    },
    "menu_settings": {
        "uz": "⚙️ Sozlamalar",
        "ru": "⚙️ Настройки",
        "en": "⚙️ Settings",
    },
    "searching": {
        "uz": "🔎 Partner qidirilmoqda...\n\n⏱ O'rtacha kutish vaqti: ~30 soniya\n🔔 Topilgan zahoti avtomatik ulanasiz.\n\nBiroz sabr qiling 🙂",
        "ru": "🔎 Ищем для вас партнёра...\n\n⏱ Среднее время ожидания: ~30 секунд\n🔔 Как только найдём — подключим вас автоматически.\n\nЧуть-чуть терпения 🙂",
        "en": "🔎 Looking for a partner...\n\n⏱ Average wait time: ~30 seconds\n🔔 You'll be connected automatically the moment we find one.\n\nHang tight 🙂",
    },
    "search_cancelled": {
        "uz": "🚫 Qidiruv bekor qilindi.\n\nIstalgan vaqt yana urinib ko'rishingiz mumkin!",
        "ru": "🚫 Поиск отменён.\n\nВы можете попробовать снова в любой момент!",
        "en": "🚫 Search cancelled.\n\nFeel free to try again anytime!",
    },
    "cancel_search_button": {
        "uz": "❌ Qidiruvni bekor qilish",
        "ru": "❌ Отменить поиск",
        "en": "❌ Cancel search",
    },
    "partner_found": {
        "uz": "🎉 Speaking Partner topildi!\n\n📚 O'rganayotgan tili: {learning}\n📈 Daraja: {level}\n🎯 Qiziqishlari: {interests}\n\n👋 Salom bering va suhbatni boshlang!",
        "ru": "🎉 Партнёр найден!\n\n📚 Изучаемый язык: {learning}\n📈 Уровень: {level}\n🎯 Интересы: {interests}\n\n👋 Поздоровайтесь и начните беседу!",
        "en": "🎉 Partner Found!\n\n📚 Learning language: {learning}\n📈 Level: {level}\n🎯 Interests: {interests}\n\n👋 Say hello and start chatting!",
    },
    "chat_controls_hint": {
        "uz": "💬 Chat davomida quyidagi tugmalardan foydalaning:\n⏭ Keyingisi — boshqa partner bilan tanishish\n🚪 Tugatish — suhbatni yakunlash\n🚩 Shikoyat — muammo haqida xabar berish",
        "ru": "💬 Во время чата используйте кнопки:\n⏭ Следующий — найти другого партнёра\n🚪 Завершить — закончить чат\n🚩 Пожаловаться — сообщить о проблеме",
        "en": "💬 During the chat, use these buttons:\n⏭ Next — meet a different partner\n🚪 End — finish the chat\n🚩 Report — flag an issue",
    },
    "next_partner_button": {
        "uz": "⏭ Keyingi partner",
        "ru": "⏭ Следующий партнёр",
        "en": "⏭ Next Partner",
    },
    "end_chat_button": {
        "uz": "🚪 Suhbatni tugatish",
        "ru": "🚪 Завершить чат",
        "en": "🚪 End Chat",
    },
    "report_button": {
        "uz": "🚩 Shikoyat qilish",
        "ru": "🚩 Пожаловаться",
        "en": "🚩 Report User",
    },
    "chat_ended_by_you": {
        "uz": "👋 Suhbat tugatildi.\n\nAsosiy menyuga qaytdingiz. Yangi partner topishni xohlaysizmi?",
        "ru": "👋 Чат завершён.\n\nВы вернулись в главное меню. Хотите найти нового партнёра?",
        "en": "👋 Chat ended.\n\nYou're back at the main menu. Want to find a new partner?",
    },
    "partner_left": {
        "uz": "😔 Partneringiz suhbatni tark etdi.\n\nXavotir olmang — yangi partner topish oson! Shunchaki pastdagi knopkadan foydalaning",
        "ru": "😔 Ваш партнёр покинул чат.\n\nНе расстраивайтесь — найти нового партнёра легко!",
        "en": "😔 Your partner left the chat.\n\nNo worries — finding a new one is easy!",
    },
    "searching_new_partner": {
        "uz": "🔎 Yangi Speaking Partner qidirilmoqda...",
        "ru": "🔎 Ищем нового партнёра...",
        "en": "🔎 Searching for another partner...",
    },
    "not_in_chat": {
        "uz": "ℹ️ Suhbatingiz tugatildi.\n\n Yangi partner topish uchun quyidagi knopkadan foydalaning 🔍",
        "ru": "ℹ️ Ваш чат завершен.\n\nИспользуйте кнопку, чтобы найти партнёра 🔍",
        "en": "ℹ️ Your chat is finished.\n\nUse the below button to find a partner 🔍 ",
    },
    "partner_unreachable": {
        "uz": "⚠️ Partneringiz botni bloklagan yoki tark etgan — xabar yetkazilmadi. Suhbat tugatildi.",
        "ru": "⚠️ Партнёр заблокировал бота или покинул его — сообщение не доставлено. Чат завершён.",
        "en": "⚠️ Your partner blocked or left the bot — your message wasn't delivered. The chat has ended.",
    },
    "banned_notice": {
        "uz": "⛔ Hisobingiz qoidalarni buzgani uchun bloklangan.",
        "ru": "⛔ Ваш аккаунт заблокирован за нарушение правил.",
        "en": "⛔ Your account has been banned for breaking the rules.",
    },
    "match_not_found": {
        "uz": "⚠️ Bu moslik topilmadi yoki endi mavjud emas.",
        "ru": "⚠️ Это совпадение не найдено или больше недоступно.",
        "en": "⚠️ This match wasn't found or is no longer available.",
    },
    "menu_ai_partner": {
        "uz": "🤖 AI suhbatdosh",
        "ru": "🤖 ИИ-собеседник",
        "en": "🤖 AI partner",
    },
    "menu_community": {
        "uz": "👥 Suhbat klubi",
        "ru": "👥 Разговорный клуб",
        "en": "👥 Speaking club",
    },
    "searching_ai_hint": {
        "uz": "🤖 Qidiruv cho'zilsa, AI suhbatdosh bilan mashq qilishni taklif qilamiz.",
        "ru": "🤖 Если поиск затянется, предложим попрактиковаться с ИИ-собеседником.",
        "en": "🤖 If it takes a while, we'll offer you an AI partner to practise with.",
    },
    "ai_offer": {
        "uz": "⏳ Qidiruv odatdagidan biroz uzoqroq davom etyapti.\n\nHoziroq mashq qilmoqchimisiz? 🤖 AI suhbatdosh darajangizga mos gaplashadi va xatolaringizni muloyimlik bilan to'g'irlaydi.\n\n🗣 {language} · {level}\n\nJonli partner qidirishga istalgan vaqtda qaytishingiz mumkin.",
        "ru": "⏳ Поиск занимает чуть больше времени, чем обычно.\n\nХотите попрактиковаться прямо сейчас? 🤖 ИИ-собеседник подстроится под ваш уровень и мягко исправит ошибки.\n\n🗣 {language} · {level}\n\nВернуться к поиску живого партнёра можно в любой момент.",
        "en": "⏳ It's taking a little longer than usual.\n\nWant to practise right now? 🤖 The AI partner talks at your level and gently corrects your mistakes.\n\n🗣 {language} · {level}\n\nYou can go back to finding a real partner any time.",
    },
    "ai_button_start": {
        "uz": "🤖 AI bilan mashq",
        "ru": "🤖 Практика с ИИ",
        "en": "🤖 Practise with AI",
    },
    "ai_button_topic": {
        "uz": "💡 Mavzu",
        "ru": "💡 Тема",
        "en": "💡 Topic",
    },
    "ai_button_human": {
        "uz": "🔍 Odam topish",
        "ru": "🔍 Найти человека",
        "en": "🔍 Find a person",
    },
    "ai_button_end": {
        "uz": "⏹ Tugatish",
        "ru": "⏹ Завершить",
        "en": "⏹ End",
    },
    "ai_intro": {
        "uz": "🤖 AI bilan mashq boshlandi!\n\n🗣 {language} · {level}\n\n• Shunchaki yozing — AI javob beradi va ✏️ xatolarni to'g'irlaydi\n• 💡 Mavzu — nima haqida gaplashishni taklif qiladi\n• 🔍 Odam topish — jonli partnerga o'tish\n• ⏹ Tugatish — mashqni yakunlash",
        "ru": "🤖 Практика с ИИ началась!\n\n🗣 {language} · {level}\n\n• Просто пишите — ИИ ответит и покажет ✏️ исправления\n• 💡 Тема — подскажет, о чём поговорить\n• 🔍 Найти человека — перейти к живому партнёру\n• ⏹ Завершить — закончить практику",
        "en": "🤖 AI practice started!\n\n🗣 {language} · {level}\n\n• Just write — the AI replies and shows ✏️ corrections\n• 💡 Topic — get something to talk about\n• 🔍 Find a person — switch to a real partner\n• ⏹ End — finish practice",
    },
    "ai_free_left": {
        "uz": "🎁 Bugun qolgan bepul AI xabarlar: {remaining}",
        "ru": "🎁 Бесплатных сообщений ИИ на сегодня: {remaining}",
        "en": "🎁 Free AI messages left today: {remaining}",
    },
    "ai_unlimited": {
        "uz": "💎 Premium: AI bilan cheksiz mashq.",
        "ru": "💎 Premium: безлимитная практика с ИИ.",
        "en": "💎 Premium: unlimited AI practice.",
    },
    "ai_already": {
        "uz": "🤖 Siz allaqachon AI bilan mashq qilyapsiz — shunchaki xabar yozing!",
        "ru": "🤖 Вы уже практикуетесь с ИИ — просто напишите сообщение!",
        "en": "🤖 You're already practising with AI — just write a message!",
    },
    "ai_text_only": {
        "uz": "✍️ AI suhbatdosh faqat matnni tushunadi — javobingizni yozib yuboring.",
        "ru": "✍️ ИИ-собеседник понимает только текст — пожалуйста, напишите ответ.",
        "en": "✍️ The AI partner understands text only — please type your answer.",
    },
    "ai_too_long": {
        "uz": "✂️ Biroz uzun — iltimos, {max} belgidan oshirmang.",
        "ru": "✂️ Слишком длинно — пожалуйста, не больше {max} символов.",
        "en": "✂️ That's a bit long — please keep messages under {max} characters.",
    },
    "ai_error": {
        "uz": "😕 AI suhbatdosh hozir javob bermadi. Birozdan keyin qayta urinib ko'ring.",
        "ru": "😕 ИИ-собеседник сейчас не ответил. Попробуйте ещё раз через минуту.",
        "en": "😕 The AI partner didn't answer this time. Please try again in a moment.",
    },
    "ai_unavailable": {
        "uz": "🤖 AI suhbatdosh hozircha mavjud emas.",
        "ru": "🤖 ИИ-собеседник сейчас недоступен.",
        "en": "🤖 The AI partner isn't available right now.",
    },
    "ai_limit_reached": {
        "uz": "🌙 Bugungi {limit} ta bepul AI xabar tugadi.\n\nErtaga yana yangilanadi — yoki cheksiz mashq uchun 💎 Premium oling. Jonli partner esa bir bosishda!",
        "ru": "🌙 Вы использовали все {limit} бесплатных сообщений ИИ на сегодня.\n\nЗавтра лимит обновится — или оформите 💎 Premium для безлимитной практики. А живой партнёр всегда в одном нажатии!",
        "en": "🌙 You've used all {limit} free AI messages for today.\n\nThey refresh tomorrow — or get 💎 Premium for unlimited AI practice. A real partner is also just a tap away!",
    },
    "ai_ended": {
        "uz": "👋 AI bilan mashq tugadi — {count} ta xabar yubordingiz. Zo'r!\n\nJonli suhbatga tayyormisiz?",
        "ru": "👋 Практика с ИИ завершена — вы отправили сообщений: {count}. Отличная работа!\n\nГотовы к живому разговору?",
        "en": "👋 AI practice finished — you sent {count} messages. Nice work!\n\nReady for a real conversation?",
    },
    "ai_idle_ended": {
        "uz": "💤 AI suhbat 30 daqiqa xabarsiz qolgani uchun yopildi. Istalgan vaqtda yangisini boshlang!",
        "ru": "💤 Чат с ИИ закрыт после 30 минут без сообщений. Начните новый в любой момент!",
        "en": "💤 Your AI chat was closed after 30 minutes without messages. Start a new one any time!",
    },
    "partner_found_tip": {
        "uz": "💡 Nima deyishni bilmayapsizmi? «Mavzu» tugmasini bosing — savol taklif qilamiz.",
        "ru": "💡 Не знаете, с чего начать? Нажмите «Тема» — подскажем вопрос.",
        "en": "💡 Not sure what to say? Tap «Topic» for a conversation starter.",
    },
    "topic_card": {
        "uz": "💡 Mavzu kartasi\n\n{topic}\n\nNavbat bilan javob bering — noto'g'ri javob yo'q 🙂",
        "ru": "💡 Карточка с темой\n\n{topic}\n\nОтвечайте по очереди — неправильных ответов нет 🙂",
        "en": "💡 Topic card\n\n{topic}\n\nTake turns answering — there are no wrong answers 🙂",
    },
    "topic_card_from_partner": {
        "uz": "💡 Partneringiz mavzu tanladi:\n\n{topic}",
        "ru": "💡 Партнёр предложил тему:\n\n{topic}",
        "en": "💡 Your partner picked a topic:\n\n{topic}",
    },
    "topic_cooldown": {
        "uz": "⏳ Bir lahza — keyingi mavzu bir necha soniyadan so'ng.",
        "ru": "⏳ Секунду — следующая тема через несколько секунд.",
        "en": "⏳ One moment — next topic in a few seconds.",
    },
    "topic_not_in_chat": {
        "uz": "💡 Mavzular suhbat paytida ishlaydi. Avval partner toping yoki AI bilan mashq boshlang!",
        "ru": "💡 Темы доступны во время чата. Сначала найдите партнёра или начните практику с ИИ!",
        "en": "💡 Topics are for chats. Find a partner or start AI practice first!",
    },
    "stats_caption": {
        "uz": "📊 LingoMatch'dagi haftangiz\n\n🗣 Suhbat daqiqalari: {minutes}\n🤝 Suhbatdoshlar: {chats}\n💬 Xabarlar: {messages}\n🤖 AI bilan xabarlar: {ai}\n🔥 Ketma-ket kunlar: {streak}\n\n{cheer}",
        "ru": "📊 Ваша неделя в LingoMatch\n\n🗣 Минут общения: {minutes}\n🤝 Собеседников: {chats}\n💬 Сообщений: {messages}\n🤖 Сообщений с ИИ: {ai}\n🔥 Дней подряд: {streak}\n\n{cheer}",
        "en": "📊 Your week on LingoMatch\n\n🗣 Minutes speaking: {minutes}\n🤝 Partners met: {chats}\n💬 Messages: {messages}\n🤖 AI practice messages: {ai}\n🔥 Day streak: {streak}\n\n{cheer}",
    },
    "stats_cheer_streak": {
        "uz": "Zo'r ketyapsiz — ketma-ketlikni uzmang! 🔥",
        "ru": "Отличный темп — не прерывайте серию! 🔥",
        "en": "You're on a roll — don't break the streak! 🔥",
    },
    "stats_cheer_default": {
        "uz": "Har bir suhbat muhim. Bu hafta kuniga bitta qisqa suhbat qilib ko'ring 💪",
        "ru": "Каждый разговор важен. Попробуйте один короткий чат в день на этой неделе 💪",
        "en": "Every chat counts. Try one short conversation a day this week 💪",
    },
    "stats_empty": {
        "uz": "📊 Bu hafta hali mashq qilinmadi.\n\nKetma-ketlikni boshlash uchun bitta qisqa suhbat kifoya — oldinga! 🚀",
        "ru": "📊 На этой неделе пока нет практики.\n\nОдного короткого чата хватит, чтобы начать серию — вперёд! 🚀",
        "en": "📊 No practice yet this week.\n\nOne short chat is enough to start your streak — let's go! 🚀",
    },
    "stats_button_off": {
        "uz": "🔕 Haftalik statistikani o'chirish",
        "ru": "🔕 Не присылать статистику",
        "en": "🔕 Stop weekly stats",
    },
    "stats_button_on": {
        "uz": "🔔 Haftalik statistikani yoqish",
        "ru": "🔔 Включить еженедельную статистику",
        "en": "🔔 Turn weekly stats on",
    },
    "stats_off_done": {
        "uz": "🔕 Haftalik statistika o'chirildi. /stats orqali istalgan vaqtda ko'rishingiz yoki qayta yoqishingiz mumkin.",
        "ru": "🔕 Еженедельная статистика отключена. Команда /stats покажет её и позволит включить снова.",
        "en": "🔕 Weekly stats are off. Use /stats any time to see them or turn them back on.",
    },
    "stats_on_done": {
        "uz": "🔔 Haftalik statistika yoqildi. Yakshanbada ko'rishguncha!",
        "ru": "🔔 Еженедельная статистика включена. До воскресенья!",
        "en": "🔔 Weekly stats are on. See you on Sunday!",
    },
    "community_announcement": {
        "uz": "👥 LingoMatch suhbat klubiga qo'shiling!\n\nGuruhimizda suhbatdosh topishingiz, maslahatlar bilan bo'lishishingiz va birga mashq qilishingiz mumkin.\n\nQo'shilish uchun pastdagi tugmani bosing 👇",
        "ru": "👥 Вступайте в разговорный клуб LingoMatch!\n\nВ нашей группе можно найти собеседников, делиться советами и практиковаться вместе.\n\nНажмите кнопку ниже, чтобы вступить 👇",
        "en": "👥 Join the LingoMatch Speaking Club!\n\nIn our group you can find speaking partners, share tips and practise together.\n\nTap below to join 👇",
    },
    "community_join_button": {
        "uz": "👥 Klubga qo'shilish",
        "ru": "👥 Вступить в клуб",
        "en": "👥 Join the club",
    },
    "delete_failed": {
        "uz": "⚠️ Akkauntni o'chirib bo'lmadi. Iltimos, keyinroq qayta urinib ko'ring.",
        "ru": "⚠️ Не удалось удалить аккаунт. Попробуйте позже.",
        "en": "⚠️ Couldn't delete your account. Please try again later.",
    },
    "report_reason_prompt": {
        "uz": "🚩 Shikoyat sababini tanlang:",
        "ru": "🚩 Выберите причину жалобы:",
        "en": "🚩 Select a reason for your report:",
    },
    "report_reason_spam": {"uz": "📩 Spam", "ru": "📩 Спам", "en": "📩 Spam"},
    "report_reason_advertising": {"uz": "📢 Reklama", "ru": "📢 Реклама", "en": "📢 Advertising"},
    "report_reason_harassment": {"uz": "🚫 Tahqirlash", "ru": "🚫 Домогательства", "en": "🚫 Harassment"},
    "report_reason_inappropriate": {
        "uz": "🤬 Nomaqbul til",
        "ru": "🤬 Неприемлемый язык",
        "en": "🤬 Inappropriate language",
    },
    "report_reason_other": {"uz": "❓ Boshqa", "ru": "❓ Другое", "en": "❓ Other"},
    "report_submitted": {
        "uz": "✅ Shikoyatingiz qabul qilindi. E'tiboringiz uchun rahmat! 🙏\n\nJamoamiz tez orada ko'rib chiqadi.",
        "ru": "✅ Ваша жалоба принята. Спасибо за бдительность! 🙏\n\nНаша команда скоро её рассмотрит.",
        "en": "✅ Your report has been submitted. Thanks for looking out! 🙏\n\nOur team will review it shortly.",
    },
    "profile_header": {
        "uz": "👤 Sizning profilingiz",
        "ru": "👤 Ваш профиль",
        "en": "👤 Your Profile",
    },
    "profile_body": {
        "uz": "🗣 Ona tili: {native}\n📚 O'rganayotgan til: {learning}\n📈 Daraja: {level}\n🧑‍🤝‍🧑 Jins: {gender}\n🎯 Qiziqishlar: {interests}\n⭐ Premium: {premium}",
        "ru": "🗣 Родной язык: {native}\n📚 Изучаемый язык: {learning}\n📈 Уровень: {level}\n🧑‍🤝‍🧑 Пол: {gender}\n🎯 Интересы: {interests}\n⭐ Премиум: {premium}",
        "en": "🗣 Native language: {native}\n📚 Learning language: {learning}\n📈 Level: {level}\n🧑‍🤝‍🧑 Gender: {gender}\n🎯 Interests: {interests}\n⭐ Premium: {premium}",
    },
    "edit_profile_button": {
        "uz": "✏️ Profilni tahrirlash",
        "ru": "✏️ Редактировать профиль",
        "en": "✏️ Edit Profile",
    },
    "premium_header": {
        "uz": "⭐ LingoMatch Premium\n\nMuloqotni keyingi bosqichga olib chiqing!",
        "ru": "⭐ LingoMatch Премиум\n\nВыведите общение на новый уровень!",
        "en": "⭐ LingoMatch Premium\n\nTake your language exchange to the next level!",
    },
    "premium_features": {
        "uz": "💎 Imkoniyatlar:\n♾ Cheksiz partnerlar\n🧑‍🤝‍🧑 Jins bo'yicha filtr\n🎯 Qiziqish bo'yicha filtr\n⚡ Navbatda ustuvorlik",
        "ru": "💎 Возможности:\n♾ Неограниченные совпадения\n🧑‍🤝‍🧑 Фильтр по полу\n🎯 Фильтр по интересам\n⚡ Приоритет в очереди",
        "en": "💎 Features:\n♾ Unlimited matches\n🧑‍🤝‍🧑 Gender filter\n🎯 Interest filter\n⚡ Priority queue",
    },
    "pay_with_stars_button": {
        "uz": "⭐ Telegram Stars orqali to'lash",
        "ru": "⭐ Оплатить через Telegram Stars",
        "en": "⭐ Pay with Telegram Stars",
    },
    "pay_with_transfer_button": {
        "uz": "💳 Karta orqali o'tkazma",
        "ru": "💳 Перевод на карту",
        "en": "💳 Pay via Card Transfer",
    },
    "transfer_instructions": {
        "uz": "💳 Quyidagi kartaga {amount} so'm o'tkazing:\n\n🔢 Karta raqami: {card}\n👤 Karta egasi: {holder}\n\n📝 {note}\n\n📸 O'tkazma chekining skrinshotini shu yerga yuboring.",
        "ru": "💳 Переведите {amount} сум на карту:\n\n🔢 Номер карты: {card}\n👤 Владелец карты: {holder}\n\n📝 {note}\n\n📸 Отправьте скриншот чека сюда.",
        "en": "💳 Transfer {amount} UZS to the card below:\n\n🔢 Card number: {card}\n👤 Card holder: {holder}\n\n📝 {note}\n\n📸 Send a screenshot of the receipt here.",
    },
    "transfer_proof_received": {
        "uz": "📸 Skrinshot qabul qilindi!\n\n⏳ Admin tasdiqlagach, Premium avtomatik faollashadi.",
        "ru": "📸 Скриншот получен!\n\n⏳ Премиум активируется автоматически после подтверждения админом.",
        "en": "📸 Screenshot received!\n\n⏳ Premium will activate automatically once an admin confirms it.",
    },
    "premium_activated": {
        "uz": "🎉 Premium faollashtirildi!\n\nEndi barcha imkoniyatlardan foydalanishingiz mumkin ⭐",
        "ru": "🎉 Премиум активирован!\n\nТеперь вам доступны все возможности ⭐",
        "en": "🎉 Premium activated!\n\nAll the perks are now unlocked for you ⭐",
    },
    "stars_payment_success": {
        "uz": "✅ To'lov muvaffaqiyatli o'tdi!\n\n🎉 Premium faollashtirildi.",
        "ru": "✅ Оплата прошла успешно!\n\n🎉 Премиум активирован.",
        "en": "✅ Payment successful!\n\n🎉 Premium has been activated.",
    },
    "settings_header": {
        "uz": "⚙️ Sozlamalar",
        "ru": "⚙️ Настройки",
        "en": "⚙️ Settings",
    },
    "settings_change_ui_language": {
        "uz": "🌐 Interfeys tilini o'zgartirish",
        "ru": "🌐 Изменить язык интерфейса",
        "en": "🌐 Change Interface Language",
    },
    "settings_delete_account": {
        "uz": "🗑 Akkauntni o'chirish",
        "ru": "🗑 Удалить аккаунт",
        "en": "🗑 Delete Account",
    },
    "delete_confirm": {
        "uz": "⚠️ Rostdan ham akkauntingizni butunlay o'chirmoqchimisiz?\n\nBu amalni qaytarib bo'lmaydi — barcha ma'lumotlaringiz yo'qoladi.",
        "ru": "⚠️ Вы уверены, что хотите полностью удалить аккаунт?\n\nЭто действие необратимо — все ваши данные будут потеряны.",
        "en": "⚠️ Are you sure you want to permanently delete your account?\n\nThis can't be undone — all your data will be lost.",
    },
    "confirm_yes": {"uz": "✅ Ha, o'chirish", "ru": "✅ Да, удалить", "en": "✅ Yes, delete"},
    "confirm_no": {"uz": "❌ Bekor qilish", "ru": "❌ Отмена", "en": "❌ Cancel"},
    "account_deleted": {
        "uz": "🗑 Akkauntingiz o'chirildi.\n\nBiz bilan bo'lganingiz uchun rahmat — xayr! 👋",
        "ru": "🗑 Ваш аккаунт удалён.\n\nСпасибо, что были с нами — прощайте! 👋",
        "en": "🗑 Your account has been deleted.\n\nThanks for being with us — goodbye! 👋",
    },
    "level_native": {"uz": "🏅 Ona tili", "ru": "🏅 Родной", "en": "🏅 Native"},
    "gender_male": {"uz": "👨 Erkak", "ru": "👨 Мужской", "en": "👨 Male"},
    "gender_female": {"uz": "👩 Ayol", "ru": "👩 Женский", "en": "👩 Female"},
    "max_interests_reached": {
        "uz": "⚠️ Siz allaqachon 5 ta qiziqish tanladingiz.\n\nDavom etish uchun avval birini bekor qiling.",
        "ru": "⚠️ Вы уже выбрали 5 интересов.\n\nЧтобы продолжить, сначала уберите один из них.",
        "en": "⚠️ You've already picked 5 interests.\n\nRemove one to add another.",
    },
    "already_in_queue": {
        "uz": "⏳ Siz allaqachon navbatdasiz.\n\nBiroz kuting, tez orada partner topamiz! Yoki qidiruvni bekor qilish uchun /stop dan foydalaning.",
        "ru": "⏳ Вы уже в очереди.\n\nНемного подождите, мы скоро найдём вам партнёра! Или используйте /stop, чтобы отменить поиск.",
        "en": "⏳ You're already in the queue.\n\nHang tight, we'll find you a partner soon! Or use /stop to cancel the search.",
    },
    "already_in_chat": {
        "uz": "💬 Siz hozir suhbatdasiz.\n\nYangisini boshlash uchun avval joriy suhbatni tugating. Yoki /stop bosing",
        "ru": "💬 Вы сейчас в чате.\n\nЧтобы начать новый, сначала завершите текущий. Или используйте /stop",
        "en": "💬 You're currently in a chat.\n\nEnd it first before starting a new one. Or use /stop",
    },
    "complete_onboarding_first": {
        "uz": "📝 Iltimos, avval profilingizni to'ldiring.\n\nBu bor-yo'g'i 1 daqiqa vaqt oladi!",
        "ru": "📝 Пожалуйста, сначала заполните профиль.\n\nЭто займёт всего минуту!",
        "en": "📝 Please complete your profile first.\n\nIt only takes a minute!",
    },
    "premium_only_feature": {
        "uz": "⭐ Bu funksiya faqat Premium foydalanuvchilar uchun.\n\nUpgrade qilish uchun Premium bo'limiga o'ting!",
        "ru": "⭐ Эта функция доступна только для Премиум пользователей.\n\nПерейдите в раздел Премиум, чтобы улучшить аккаунт!",
        "en": "⭐ This feature is only available for Premium users.\n\nCheck out the Premium section to upgrade!",
    },


"start_intro": {
    "uz": "🤝 LingoMatch — bu til o'rganish uchun speaking partneri topishga yordam beruvchi bot.\n\nBotdan foydalanish juda oson:\n1️⃣ Profilingizni to'ldirasiz\n2️⃣ \"🔍 Partner topish\" tugmasни bosasiz\n3️⃣ Sizga mos partner topilgach, suhbatни boshlaysiz!\n\nBoshladik 👇",
    "ru": "🤝 LingoMatch — бот, который помогает найти партнёра для языкового обмена.\n\nПользоваться очень просто:\n1️⃣ Заполните профиль\n2️⃣ Нажмите «🔍 Найти партнёра»\n3️⃣ Как только найдём подходящего собеседника — начинайте общение!\n\nНачнём 👇",
    "en": "🤝 LingoMatch is a bot that helps you find a language exchange partner to practice with.\n\nHere's how it works:\n1️⃣ Fill in your profile\n2️⃣ Tap \"🔍 Find Partner\"\n3️⃣ Once we match you, start chatting!\n\nLet's get started 👇",
},



"main_menu_header": {
    "uz": "👋 Xush kelibsiz, {name}!\n\nMana sizning profilingiz:",
    "ru": "👋 С возвращением, {name}!\n\nВот ваш профиль:",
    "en": "👋 Welcome back, {name}!\n\nHere's your profile:",
},


"main_menu_footer": {
    "uz": "\n👇 Speaking partner topish uchun pastdagi \"🔍 Partner topish\" tugmasini bosing.",
    "ru": "\n👇 Чтобы найти собеседника, нажмите кнопку \"🔍 Найти партнёра\" ниже.",
    "en": "\n👇 Tap the \"🔍 Find Partner\" button below to find a speaking partner.",
},


"filters_menu_button": {
    "uz": "🎛 Premium uchun moslashtirilgan filtrlar",
    "ru": "🎛 Персональные фильтры",
    "en": "🎛 Custom Filters",
},
"filters_header": {
    "uz": "🎛 Filtrlaringiz\n\nSizda Premium bor. Shuning uchun bu sozlamalar faqat siz uchun partner tanlashda ishlatiladi.",
    "ru": "🎛 Ваши фильтры\n\nЭти настройки используются только при подборе партнёра для вас.",
    "en": "🎛 Your Filters\n\nThese settings are only used when finding a partner for you.",
},
"filters_gender_prompt": {
    "uz": "🧑‍🤝‍🧑 Speaking Partner jinsini tanlang:",
    "ru": "🧑‍🤝‍🧑 Выберите пол партнёра:",
    "en": "🧑‍🤝‍🧑 Choose partner gender:",
},
"filter_gender_any": {"uz": "🌍 Farqi yo'q", "ru": "🌍 Не важно", "en": "🌍 Any"},
"filters_interests_prompt": {
    "uz": "🎯 Umumiy bo'lishi kerak bo'lgan qiziqishlarni tanlang (ixtiyoriy):",
    "ru": "🎯 Выберите общие интересы (необязательно):",
    "en": "🎯 Pick interests your partner should share (optional):",
},
"filters_saved": {
    "uz": "✅ Filtrlaringiz saqlandi!",
    "ru": "✅ Ваши фильтры сохранены!",
    "en": "✅ Your filters have been saved!",
},


"other_button": {"uz": "🌐 Boshqa", "ru": "🌐 Другой", "en": "🌐 Other"},


# ─────────────────────────────────────────────────────────────
# Referral program
# ─────────────────────────────────────────────────────────────
"invite_header": {
    "uz": "🚀 Do'stlaringizni taklif qiling!\n\nHavolangiz:\n{link}\n\nDo'stingiz shu havola orqali kirib, ro'yxatdan o'tsa, taklifingiz hisoblanadi ✅\n\n👥 Muvaffaqiyatli takliflar: {count}\n🏅 Darajangiz: {badge}\n\nEng ko'p taklif qilganlar ro'yxatini /leaderboard buyrug'i orqali ko'rishingiz mumkin.",
    "ru": "🚀 Приглашайте друзей!\n\nВаша ссылка:\n{link}\n\nКогда друг перейдёт по ней и завершит регистрацию, приглашение засчитается ✅\n\n👥 Успешные приглашения: {count}\n🏅 Ваш уровень: {badge}\n\nКоманда /leaderboard покажет топ пригласивших.",
    "en": "🚀 Invite your friends!\n\nYour personal link:\n{link}\n\nWhen a friend joins and completes onboarding through it, your referral count goes up automatically ✅\n\n👥 Successful referrals: {count}\n🏅 Your badge: {badge}\n\nUse /leaderboard to see the top referrers.",
},
"badge_none": {
    "uz": "Hali yo'q — birinchi taklifingizni yuboring! 🌱",
    "ru": "Пока нет — отправьте первое приглашение! 🌱",
    "en": "None yet — send your first invite! 🌱",
},
"badge_ambassador": {"uz": "📣 Elchi", "ru": "📣 Амбассадор", "en": "📣 Ambassador"},
"badge_community_builder": {
    "uz": "🚀 Jamoat quruvchisi",
    "ru": "🚀 Строитель сообщества",
    "en": "🚀 Community Builder",
},
"badge_global_connector": {
    "uz": "🌍 Global aloqachi",
    "ru": "🌍 Глобальный коннектор",
    "en": "🌍 Global Connector",
},
"badge_legend": {"uz": "👑 Afsona", "ru": "👑 Легенда", "en": "👑 Legend"},
"leaderboard_header": {
    "uz": "🏆 Eng faol takliflovchilar",
    "ru": "🏆 Топ пригласивших",
    "en": "🏆 Top Referrers",
},
"leaderboard_empty": {
    "uz": "🏆 Hozircha reyting bo'sh. Birinchi bo'lib do'stlaringizni taklif qiling!",
    "ru": "🏆 Рейтинг пока пуст. Станьте первым, кто пригласит друзей!",
    "en": "🏆 The leaderboard is empty so far. Be the first to invite some friends!",
},
"leaderboard_your_stats": {
    "uz": "👤 Sizning natijangiz: {count} ta taklif — {badge}",
    "ru": "👤 Ваш результат: {count} приглашений — {badge}",
    "en": "👤 Your stats: {count} referrals — {badge}",
},
"leaderboard_cta": {
    "uz": "Ro'yxatga chiqish yoki undan yuqoriga ko'tarilish uchun /share buyrug'i orqali shaxsiy havolangizni oling va do'stlaringizga yuboring — quyidagi tugma bilan bir bosishda! 🚀",
    "ru": "Чтобы попасть в рейтинг или подняться выше, отправьте /share, чтобы получить свою ссылку, и поделитесь ею с друзьями — можно прямо кнопкой ниже 🚀",
    "en": "To get on the board (or climb it), grab your link with /share and send it to friends — one tap with the button below 🚀",
},
"share_with_friends_button": {
    "uz": "📤 Do'stlarga yuborish",
    "ru": "📤 Отправить другу",
    "en": "📤 Send to Friends",
},
"referral_self_notice": {
    "uz": "😊 O'zingizni taklif qilib ko'rish ajoyib, lekin taklif faqat siz uni do'stlaringizga yuborganingizda hisoblanadi!\n\nHavolangizni olish uchun /invite ni bosing va \"📤 Do'stlarga yuborish\" tugmasi orqali ulashing 🚀",
    "ru": "😊 Приятно, что вы попробовали свою же ссылку, но приглашение засчитывается, только если вы отправите её другу!\n\nОткройте /invite и поделитесь ссылкой через кнопку «📤 Отправить другу» 🚀",
    "en": "😊 It's great that you tried your own link — but a referral only counts once you send it to a friend!\n\nOpen /invite and use the \"📤 Send to Friends\" button to share it 🚀",
},
"referral_already_registered": {
    "uz": "✅ Siz allaqachon LingoMatch a'zosisiz, shuning uchun bu havola siz uchun hisoblanmaydi.\n\nAsosiy menyuga xush kelibsiz!",
    "ru": "✅ Вы уже зарегистрированы в LingoMatch, поэтому эта ссылка не засчитывается для вас.\n\nДобро пожаловать в главное меню!",
    "en": "✅ You're already a LingoMatch member, so this link can't be counted for you.\n\nWelcome back to the main menu!",
},
"referral_success_referrer": {
    "uz": "🎉 Do'stingiz {name} sizning taklif havolangiz orqali LingoMatch'ga qo'shildi! Zo'r ish qildingiz 🙌\n\nEng yaxshi til o'rganuvchilarni ko'rish uchun /leaderboard buyrug'ini yuboring.",
    "ru": "🎉 Ваш друг {name} присоединился к LingoMatch по вашей реферальной ссылке! Отличная работа 🙌\n\nПосмотрите лучших изучающих языки через /leaderboard.",
    "en": "🎉 Your friend {name} just joined LingoMatch through your referral! That's awesome 🙌\n\nCheck /leaderboard to see the best language learners.",
},
"referral_welcome_joined": {
    "uz": "🎉 LingoMatch'ga xush kelibsiz! Siz do'stingizning taklif havolasi orqali qo'shildingiz 🤝\n\nMana sizning shaxsiy taklif havolangiz — do'stlaringizni ham taklif qiling:\n{link}\n\nEng yaxshi til o'rganuvchilarni ko'rish uchun /leaderboard buyrug'ini yuboring.",
    "ru": "🎉 Добро пожаловать в LingoMatch! Вы присоединились по приглашению друга 🤝\n\nВот ваша собственная реферальная ссылка — приглашайте своих друзей:\n{link}\n\nПосмотрите лучших изучающих языки через /leaderboard.",
    "en": "🎉 Welcome to LingoMatch! You joined through a friend's referral 🤝\n\nHere's your own referral link — invite your friends too:\n{link}\n\nCheck /leaderboard to see the best language learners.",
},
"referral_someone": {"uz": "Do'stingiz", "ru": "Ваш друг", "en": "A friend"},

"subscription_required": {
    "uz": "🌟 <b>Davom etishdan oldin...</b>\n\nBotdan foydalanish uchun quyidagi kanal(lar)ga obuna bo'ling 👇\n\nObuna bo'lgach, \"✅ Tekshirish\" tugmasini bosing.",
    "ru": "🌟 <b>Прежде чем продолжить...</b>\n\nЧтобы пользоваться ботом, подпишитесь на канал(ы) ниже 👇\n\nПосле подписки нажмите «✅ Проверить».",
    "en": "🌟 <b>Before you continue...</b>\n\nPlease subscribe to the channel(s) below to use the bot 👇\n\nOnce you've joined, tap \"✅ Check\".",
},
"subscription_check_button": {
    "uz": "✅ Tekshirish",
    "ru": "✅ Проверить",
    "en": "✅ Check Subscription",
},
"subscription_checking": {
    "uz": "🔍 Tekshirilmoqda...",
    "ru": "🔍 Проверяем...",
    "en": "🔍 Checking...",
},
"subscription_still_required": {
    "uz": "❌ <b>Deyarli tayyor!</b>\n\nSiz hali barcha kerakli kanallarga obuna bo'lmadingiz.\n\n🔁 Iltimos, barchasiga obuna bo'lib, qayta tekshiring.",
    "ru": "❌ <b>Почти готово!</b>\n\nВы подписались не на все обязательные каналы.\n\n🔁 Пожалуйста, подпишитесь на все каналы и попробуйте снова.",
    "en": "❌ <b>Almost there!</b>\n\nYou haven't subscribed to all the required channels yet.\n\n🔁 Please subscribe to all of them and check again.",
},
"subscription_success": {
    "uz": "🎉 <b>Ajoyib!</b> Endi botdan bemalol foydalanishingiz mumkin ✅",
    "ru": "🎉 <b>Отлично!</b> Теперь вы можете свободно пользоваться ботом ✅",
    "en": "🎉 <b>Perfect!</b> You're all set to use the bot now ✅",
},


"ask_learning_goal": {
        "uz": "🎯 Yana bir savol: nima uchun til o'rganmoqchisiz?\n\nBu partneringizga mos suhbat mavzularini tanlashga yordam beradi.",
        "ru": "🎯 Ещё один вопрос: зачем вы изучаете язык?\n\nЭто поможет подобрать темы для разговора с партнёром.",
        "en": "🎯 One more thing: why are you learning this language?\n\nThis helps match you with someone who wants to talk about the same things.",
    },
    "menu_discover": {"uz": "🎯 Anketalarni ko'rish", "ru": "🎯 Смотреть анкеты", "en": "🎯 Discover Learners"},
    "menu_matches": {"uz": "❤️ Partnerlar", "ru": "❤️ Мои совпадения", "en": "❤️ My Matches"},
    "like_button": {"uz": "🎯 Yoqdi", "ru": "🎯 Like", "en": "🎯 I'd Practice"},
    "pass_button": {"uz": "➡️ O'tkazish", "ru": "➡️ Пропустить", "en": "➡️ Skip"},
    "anketa_intro": {"uz": "👀 Yangi anketa:", "ru": "👀 Новая анкета:", "en": "👀 New profile:"},
    "anketa_card": {
        "uz": "🗣 Ona tili: {native}\n📚 O'rganayotgan til: {learning}\n📈 Daraja: {level}\n🎯 Maqsad: {goal}\n✨ Qiziqishlar: {interests}",
        "ru": "🗣 Родной язык: {native}\n📚 Изучаемый язык: {learning}\n📈 Уровень: {level}\n🎯 Цель: {goal}\n✨ Интересы: {interests}",
        "en": "🗣 Native language: {native}\n📚 Learning: {learning}\n📈 Level: {level}\n🎯 Goal: {goal}\n✨ Interests: {interests}",
    },
    "no_more_profiles": {
        "uz": "🙌 Hozircha yangi anketalar tugadi!\n\nKeyinroq qaytib ko'ring — doim yangi foydalanuvchilar qo'shiladi 🌱",
        "ru": "🙌 Новых анкет пока нет!\n\nЗаходите позже — пользователей становится больше каждый день 🌱",
        "en": "🙌 You're all caught up — no new profiles right now!\n\nCheck back soon, new learners join every day 🌱",
    },
    "someone_liked_you": {
        "uz": "💌 Kimdir sizning profilingiz bilan mashq qilishni xohlaydi!",
        "ru": "💌 Кто-то хочет практиковаться с вами!",
        "en": "💌 Someone wants to practice with you!",
    },
    "its_a_match": {
        "uz": "🎉 Bu — moslik!\n\nIkkovingiz ham {learning} tilida mashq qilishni xohlaysiz.",
        "ru": "🎉 Это совпадение!\n\nВы оба хотите практиковать {learning}.",
        "en": "🎉 It's a match!\n\nYou both want to practice {learning}.",
    },
    "start_chatting_button": {"uz": "💬 Suhbatni boshlash", "ru": "💬 Начать чат", "en": "💬 Start Chatting"},
    "keep_discovering_button": {"uz": "🎯 Davom etish", "ru": "🎯 Смотреть дальше", "en": "🎯 Keep Discovering"},
    "my_matches_header": {"uz": "❤️ Sizning mosliklaringiz:", "ru": "❤️ Ваши совпадения:", "en": "❤️ Your matches:"},
    "no_matches_yet": {
        "uz": "🔍 Hali hech kim bilan moslik yo'q.\n\n\"🎯 Anketalarni ko'rish\" tugmasidan boshlang!",
        "ru": "🔍 Совпадений пока нет.\n\nНачните с кнопки «🎯 Смотреть анкеты»!",
        "en": "🔍 No matches yet.\n\nTap \"🎯 Discover Learners\" to get started!",
    },
    "partner_busy": {
        "uz": "💬 Bu foydalanuvchi hozir boshqa suhbatda.\n\nBiroz keyin qayta urinib ko'ring.",
        "ru": "💬 Этот пользователь сейчас в другом чате.\n\nПопробуйте немного позже.",
        "en": "💬 This person is currently in another chat.\n\nTry again a bit later.",
    },
    "swipe_feature_announcement": {
        "uz": "🆕 Yangilik! Endi boshqa o'rganuvchilarning anketalarini ko'rib, \"🎯 Yoqdi\" yoki \"➡️ O'tkazish\" tugmalarini bosishingiz mumkin. Ikkovingiz ham bossangiz, bu moslik degani va birgalikda til o'rganishingiz mumkin! 🎉\n\nBirinchi anketa:",
        "ru": "🆕 Новинка! Теперь можно смотреть анкеты других учеников и нажимать «🎯 Хочу практиковаться» или «➡️ Пропустить». Если понравитесь друг другу — это совпадение! 🎉\n\nВаша первая анкета:",
        "en": "🆕 New feature! Browse other learners' profiles and tap \"🎯 I'd Practice\" or \"➡️ Skip\". If you both like each other — it's a match! 🎉\n\nHere's your first profile:",
    },

    "like_sent_notice": {
        "uz": "✅ Laykingiz yuborildi!\n\nAgar u ham sizga layk bossa — siz mos kelasiz va birga mashq qila olasiz 🎉",
        "ru": "✅ Лайк отправлен!\n\nЕсли этот человек тоже поставит вам лайк — вы совпадёте и сможете практиковаться вместе 🎉",
        "en": "✅ Your like was sent!\n\nIf they like you back, you'll match and can start practicing together 🎉",
    },

     "anketa_howto": {
        "uz": "Pastdagi tugmalardan birini tanlang. Agar \"🎯 Yoqdi\" bossangiz, bu odamga xabar boradi. U ham sizga layk bossa — bu moslik va birga mashq qila olasiz! 🎉",
        "ru": "Выберите одну из кнопок ниже. Если нажмёте «🎯 Хочу практиковаться», человек получит уведомление. Если он тоже лайкнет вас в ответ — это совпадение, и вы сможете начать практиковаться вместе! 🎉",
        "en": "Choose a button below. If you tap \"🎯 I'd Practice\", they'll get notified. If they like you back too — it's a match, and you can start practicing together! 🎉",
    },

"swipe_announcement_standalone": {
        "uz": (
            "🎉 <b>Botimizda yangi funksiya — Anketalarni ko'rish!</b>\n\n"
            "Endi boshqa til o'rganuvchilarning anketalarini ko'rib chiqishingiz mumkin:\n"
            "🗣 Ona tili va o'rganayotgan tili\n"
            "📈 Darajasi\n"
            "🎯 Maqsadi (IELTS, sayohat, biznes va h.k.)\n"
            "✨ Qiziqishlari\n\n"
            "Har bir anketada 2 ta tugma bor:\n"
            "🎯 <b>Birga mashq qilaman</b> — sizga yoqqan bo'lsa\n"
            "➡️ <b>O'tkazish</b> — keyingisiga o'tish uchun\n\n"
            "Agar siz bosgan odam ham sizga layk bossa — bu <b>moslik</b>! 🎉 Va darhol suhbatni boshlashingiz mumkin.\n\n"
            "🎯 Anketalarni ko'rish — asosiy menyudagi tugma orqali boshlang!"
        ),
        "ru": (
            "🎉 <b>Новая функция — Смотреть анкеты!</b>\n\n"
            "Теперь вы можете просматривать анкеты других изучающих язык:\n"
            "🗣 Родной и изучаемый язык\n"
            "📈 Уровень\n"
            "🎯 Цель (IELTS, путешествия, бизнес и т.д.)\n"
            "✨ Интересы\n\n"
            "У каждой анкеты есть 2 кнопки:\n"
            "🎯 <b>Хочу практиковаться</b> — если понравилась анкета\n"
            "➡️ <b>Пропустить</b> — чтобы посмотреть следующую\n\n"
            "Если человек тоже лайкнет вас — это <b>совпадение</b>! 🎉 И вы сразу сможете начать общение.\n\n"
            "🎯 Начните прямо сейчас через кнопку «Смотреть анкеты» в главном меню!"
        ),
        "en": (
            "🎉 <b>New feature — Discover Learners!</b>\n\n"
            "You can now browse other learners' profiles, showing:\n"
            "🗣 Native and learning language\n"
            "📈 Level\n"
            "🎯 Goal (IELTS, travel, business, etc.)\n"
            "✨ Interests\n\n"
            "Each profile has 2 buttons:\n"
            "🎯 <b>I'd Practice</b> — if you like what you see\n"
            "➡️ <b>Skip</b> — to move to the next one\n\n"
            "If that person likes you back too — it's a <b>match</b>! 🎉 And you can start chatting right away.\n\n"
            "🎯 Tap \"Discover Learners\" in the main menu to try it now!"
        ),
    },


}


GOAL_OPTIONS = ["ielts", "travel", "business", "culture", "general"]

GOAL_NAMES = {
    "ielts":    {"uz": "🎓 IELTS/imtihon",     "ru": "🎓 IELTS/экзамен",     "en": "🎓 IELTS/Exam prep"},
    "travel":   {"uz": "✈️ Sayohat",           "ru": "✈️ Путешествия",       "en": "✈️ Travel"},
    "business": {"uz": "💼 Biznes",            "ru": "💼 Бизнес",            "en": "💼 Business"},
    "culture":  {"uz": "🎭 Til va madaniyat",  "ru": "🎭 Язык и культура",   "en": "🎭 Language & culture"},
    "general":  {"uz": "💬 Umumiy muloqot",    "ru": "💬 Общее общение",     "en": "💬 General conversation"},
}

def goal_name(code: str, lang: str = "en") -> str:
    return GOAL_NAMES.get(code, {}).get(lang, code)


# ─────────────────────────────────────────────────────────────
# Languages users can pick as native/learning language
# (not the UI language — UI is only uz/ru/en)
# ─────────────────────────────────────────────────────────────
LANGUAGE_OPTIONS = [
    "uz", "ru", "en", "tr", "ar", "es", "fr",
    "de", "it", "pt", "zh", "ja", "ko", "hi",
    "kk", "ky", "tg", "fa",
]

# Flag emoji shown next to each language name in keyboards
LANGUAGE_FLAGS = {
    "uz": "🇺🇿",
    "ru": "🇷🇺",
    "en": "🇬🇧",
    "tr": "🇹🇷",
    "ar": "🇸🇦",
    "es": "🇪🇸",
    "fr": "🇫🇷",
    "de": "🇩🇪",
    "it": "🇮🇹",
    "pt": "🇵🇹",
    "zh": "🇨🇳",
    "ja": "🇯🇵",
    "ko": "🇰🇷",
    "hi": "🇮🇳",
    "kk": "🇰🇿",
    "ky": "🇰🇬",
    "tg": "🇹🇯",
    "fa": "🇮🇷",
}

LANGUAGE_NAMES = {
    "uz": {"uz": "O'zbekcha", "ru": "Узбекский", "en": "Uzbek"},
    "ru": {"uz": "Ruscha", "ru": "Русский", "en": "Russian"},
    "en": {"uz": "Inglizcha", "ru": "Английский", "en": "English"},
    "tr": {"uz": "Turkcha", "ru": "Турецкий", "en": "Turkish"},
    "ar": {"uz": "Arabcha", "ru": "Арабский", "en": "Arabic"},
    "es": {"uz": "Ispancha", "ru": "Испанский", "en": "Spanish"},
    "fr": {"uz": "Fransuzcha", "ru": "Французский", "en": "French"},
    "de": {"uz": "Nemischa", "ru": "Немецкий", "en": "German"},
    "it": {"uz": "Italyancha", "ru": "Итальянский", "en": "Italian"},
    "pt": {"uz": "Portugalcha", "ru": "Португальский", "en": "Portuguese"},
    "zh": {"uz": "Xitoycha", "ru": "Китайский", "en": "Chinese"},
    "ja": {"uz": "Yaponcha", "ru": "Японский", "en": "Japanese"},
    "ko": {"uz": "Koreyscha", "ru": "Корейский", "en": "Korean"},
    "hi": {"uz": "Hindcha", "ru": "Хинди", "en": "Hindi"},
    "kk": {"uz": "Qozoqcha", "ru": "Казахский", "en": "Kazakh"},
    "ky": {"uz": "Qirg'izcha", "ru": "Киргизский", "en": "Kyrgyz"},
    "tg": {"uz": "Tojikcha", "ru": "Таджикский", "en": "Tajik"},
    "fa": {"uz": "Forscha", "ru": "Персидский", "en": "Persian"},
}

LEVEL_OPTIONS = ["A1", "A2", "B1", "B2", "C1", "C2", "native"]

INTEREST_NAMES = {
    "programming": {"uz": "💻 Dasturlash", "ru": "💻 Программирование", "en": "💻 Programming"},
    "movies": {"uz": "🎬 Filmlar", "ru": "🎬 Фильмы", "en": "🎬 Movies"},
    "football": {"uz": "⚽ Futbol", "ru": "⚽ Футбол", "en": "⚽ Football"},
    "chess": {"uz": "♟ Shaxmat", "ru": "♟ Шахматы", "en": "♟ Chess"},
    "music": {"uz": "🎵 Musiqa", "ru": "🎵 Музыка", "en": "🎵 Music"},
    "travel": {"uz": "✈️ Sayohat", "ru": "✈️ Путешествия", "en": "✈️ Travel"},
    "business": {"uz": "💼 Biznes", "ru": "💼 Бизнес", "en": "💼 Business"},
    "reading": {"uz": "📖 Kitob o'qish", "ru": "📖 Чтение", "en": "📖 Reading"},
    "anime": {"uz": "🎌 Anime", "ru": "🎌 Аниме", "en": "🎌 Anime"},
    "cooking": {"uz": "🍳 Pazandachilik", "ru": "🍳 Кулинария", "en": "🍳 Cooking"},
    "technology": {"uz": "🖥 Texnologiya", "ru": "🖥 Технологии", "en": "🖥 Technology"},
    "startups": {"uz": "🚀 Startaplar", "ru": "🚀 Стартапы", "en": "🚀 Startups"},
}


def t(key: str, lang: str = "en", **kwargs) -> str:
    """Fetch a translated string and format it with kwargs if provided."""
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry.get("en") or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text


def language_name(code: str, lang: str = "en") -> str:
    """Plain language name, no flag (used in profile text etc.)."""
    return LANGUAGE_NAMES.get(code, {}).get(lang, code)


def language_label(code: str, lang: str = "en") -> str:
    """Flag + language name, for buttons."""
    flag = LANGUAGE_FLAGS.get(code, "")
    name = language_name(code, lang)
    return f"{flag} {name}".strip()


def interest_name(code: str, lang: str = "en") -> str:
    return INTEREST_NAMES.get(code, {}).get(lang, code)