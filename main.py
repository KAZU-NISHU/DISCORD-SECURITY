import threading
import bot
import dashboard

t1 = threading.Thread(target=lambda: bot.bot.run(bot.TOKEN))
t2 = threading.Thread(target=lambda: dashboard.app.run(host="0.0.0.0", port=5000))

t1.start()
t2.start()
t1.join()
t2.join()
