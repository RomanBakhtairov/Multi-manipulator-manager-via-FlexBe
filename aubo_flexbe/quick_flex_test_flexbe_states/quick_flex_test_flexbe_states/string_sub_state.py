#!/usr/bin/env python3

from flexbe_core import EventState, Logger
from flexbe_core.proxy import ProxySubscriberCached
from flexbe_core.proxy.qos import QOS_DEFAULT
from std_msgs.msg import String   # <-- импортируем реальный класс


class LogStringSubscriber(EventState):
    """
    Состояние, которое подписывается на строковый топик (std_msgs/String)
    и при получении сообщения пишет его в лог.

    -- topic    string    Имя топика для подписки.

    <= done              Сообщение получено и залогировано.
    <= unavailable       Топик недоступен при входе в состояние.
    """

    def __init__(self, topic):
        super().__init__(outcomes=['done', 'unavailable'], output_keys=['message'])
        self._topic = topic
        self._connected = False
        self._sub = None

        # Пытаемся подключиться сразу, но если не выйдет – повторим при входе
        if not self._connect():
            Logger.logwarn('Topic %s for state %s not yet available. Will retry on enter.'
                           % (self._topic, self.name))

    def on_stop(self):
        """Отписываемся при остановке поведения."""
        if self._connected:
            ProxySubscriberCached.unsubscribe_topic(self._topic, inst_id=id(self))
            self._connected = False

    def on_enter(self, userdata):
        """При входе проверяем подключение; если не подключены – пытаемся снова."""
        if not self._connected:
            if self._connect():
                userdata.message = None
                Logger.loginfo('Successfully subscribed to topic %s' % self._topic)
            else:
                Logger.logwarn('Topic %s still not available, giving up.' % self._topic)

    def execute(self, userdata):
        """Ожидаем сообщение; когда оно приходит – логируем и завершаемся."""
        if not self._connected:
            return 'unavailable'

        if self._sub.has_msg(self._topic):
            msg = self._sub.get_last_msg(self._topic)
            self._sub.remove_last_msg(self._topic)
            Logger.loginfo('Received on %s: "%s"' % (self._topic, msg.data))
            userdata.message = msg.data
            return 'done'

        # Сообщения нет – остаёмся в состоянии (блокируем выполнение)
        return None

    def _connect(self):
        """Создаём подписку через ProxySubscriberCached с типом String."""
        try:
            # Передаём класс String, а не строку – это самый надёжный способ
            self._sub = ProxySubscriberCached(
                {self._topic: String},   # <-- реальный класс
                qos=QOS_DEFAULT,
                inst_id=id(self)
            )
            self._connected = True
            return True
        except Exception as e:
            Logger.logerr('Failed to subscribe to %s: %s' % (self._topic, str(e)))
            return False