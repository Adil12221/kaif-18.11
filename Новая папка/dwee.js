import { Telegraf } from "telegraf";

const bot = new Telegraf(process.env.'8009782354:AAHQ0YckUogaANeaeItVU-l32YS3GunsNas'); 

bot.start((ctx) => {
  ctx.reply("Добро пожаловать в контакт-бот 🚀");
});

bot.command("mycard", (ctx) => {
  ctx.reply(`Твоя карточка: ${ctx.from.username}`);
});

bot.launch();
bot.command("start", (ctx) => {
  ctx.reply("Открыть приложение", {
    reply_markup: {
      inline_keyboard: [[
        {
          text: "🚀 Открыть WebApp",
          web_app: { url: "https://your-site.com" }
        }
      ]]
    }
  });
});
const tg = window.Telegram.WebApp;

const initData = tg.initData;
const user = tg.initDataUnsafe.user;

console.log(user);
fetch("/auth", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ initData })
});
fetch("/auth", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ initData })
});