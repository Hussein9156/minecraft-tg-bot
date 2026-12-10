const TelegramBot = require('node-telegram-bot-api');
const bedrock = require('bedrock-protocol');

// ================= الإعدادات =================
const BOT_TOKEN = process.env.BOT_TOKEN || "ضع_توكن_البوت_هنا";
const bot = new TelegramBot(BOT_TOKEN, { polling: true });

let client = null;
let moveInterval = null;
let reconnectTimeout = null;
let shouldStayConnected = false;

let bedrockConfig = {
    host: "Hussein01.aternos.me",
    port: 16816,
    username: "AFK_Bedrock_Bot",
    version: "26.70"
};

// ================= دالة اتصال لاعب البيدروك =================
function connectBedrockBot(chatId) {
    if (client) {
        try { client.close(); } catch (e) {}
        client = null;
    }
    clearInterval(moveInterval);
    clearTimeout(reconnectTimeout);

    const verLabel = bedrockConfig.version ? `\n🔢 **إصدار البيدروك:** \`${bedrockConfig.version}\`` : "";
    bot.sendMessage(
        chatId,
        `⏳ جاري دخول لاعب **Bedrock** (${bedrockConfig.username}) إلى:\n🌐 \`${bedrockConfig.host}:${bedrockConfig.port}\`${verLabel}`,
        { parse_mode: "Markdown" }
    );

    try {
        const options = {
            host: bedrockConfig.host,
            port: parseInt(bedrockConfig.port),
            username: bedrockConfig.username,
            offline: true,
            followPort: true
        };

        if (bedrockConfig.version && bedrockConfig.version.toLowerCase() !== "auto") {
            options.version = bedrockConfig.version;
        }

        client = bedrock.createClient(options);

        client.on('spawn', () => {
            bot.sendMessage(
                chatId,
                `✅ **تم دخول لاعب Bedrock بنجاح!**\nالآن سيتحرك تلقائياً داخل السيرفر لمنع الخمول.`,
                { parse_mode: "Markdown" }
            );

            moveInterval = setInterval(() => {
                if (!client) return;
                try {
                    client.queue('animate', {
                        action_id: 1,
                        runtime_entity_id: client.entityId
                    });
                } catch (err) {}
            }, 2000);
        });

        client.on('disconnect', (packet) => {
            clearInterval(moveInterval);
            if (shouldStayConnected) {
                bot.sendMessage(
                    chatId,
                    `⚠️ انفصل لاعب Bedrock (${packet.reason || 'انقطع الاتصال'}). إعادة المحاولة خلال 10 ثوانٍ...`
                );
                reconnectTimeout = setTimeout(() => connectBedrockBot(chatId), 10000);
            }
        });

        client.on('error', (err) => {
            clearInterval(moveInterval);
            if (shouldStayConnected) {
                bot.sendMessage(
                    chatId,
                    `❌ خطأ اتصال Bedrock: \`${err.message}\`\nإعادة المحاولة خلال 15 ثانية...`,
                    { parse_mode: "Markdown" }
                );
                reconnectTimeout = setTimeout(() => connectBedrockBot(chatId), 15000);
            }
        });

    } catch (error) {
        bot.sendMessage(chatId, `❌ فشل تشغيل عميل Bedrock: \`${error.message}\``, { parse_mode: "Markdown" });
    }
}

// ================= أوامر تيليجرام =================
bot.onText(/\/start/, (msg) => {
    const text = (
        "🎮 **بوت لاعب ماين كرافت Bedrock فقط**\n\n" +
        "لإدخال اللاعب وتحديد إصدار البيدروك:\n" +
        "`/join Hussein01.aternos.me 16816 26.70`\n\n" +
        "لتغيير إصدار البيدروك فقط:\n" +
        "`/ver 26.70` أو `/ver auto`\n\n" +
        "لإخراج اللاعب وإيقاف المحاولات:\n" +
        "`/leave`"
    );
    bot.sendMessage(msg.chat.id, text, { parse_mode: "Markdown" });
});

bot.onText(/\/ver (.+)/, (msg, match) => {
    const chatId = msg.chat.id;
    const newVer = match[1].trim();
    bedrockConfig.version = newVer;
    bot.sendMessage(chatId, `✅ تم ضبط إصدار Bedrock على: \`${newVer}\``, { parse_mode: "Markdown" });
});

bot.onText(/\/join (.+)/, (msg, match) => {
    const chatId = msg.chat.id;
    const args = match[1].trim().split(/[\s:]+/);

    if (args.length < 2) {
        return bot.sendMessage(
            chatId,
            "⚠️ اكتب الـ IP وبورت البيدروك (والإصدار اختيارياً) هكذا:\n`/join Hussein01.aternos.me 16816 26.70`",
            { parse_mode: "Markdown" }
        );
    }

    bedrockConfig.host = args[0];
    bedrockConfig.port = parseInt(args[1]);
    if (args[2]) {
        bedrockConfig.version = args[2];
    }

    shouldStayConnected = true;
    connectBedrockBot(chatId);
});

bot.onText(/\/leave/, (msg) => {
    shouldStayConnected = false;
    clearInterval(moveInterval);
    clearTimeout(reconnectTimeout);
    if (client) {
        try { client.close(); } catch (e) {}
        client = null;
    }
    bot.sendMessage(msg.chat.id, "🛑 تم إخراج لاعب Bedrock وإيقاف إعادة الاتصال.");
});
