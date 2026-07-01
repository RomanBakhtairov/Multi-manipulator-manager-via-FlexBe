#!/usr/bin/env python3

from flexbe_core import EventState

class StringMatchStateMy(EventState):
    """
    Сравнивает userdata.message с набором строк и возвращает соответствующий исход.
    
    outcomes[0..N-1] — исходы для conditions[0..N-1]
    outcomes[N] — исход по умолчанию (если ни одно условие не выполнено)
    """
    def __init__(self, outcomes, conditions):
        super().__init__(outcomes=outcomes, input_keys=['message'])
        self._conditions = conditions

    def execute(self, userdata):
        for i, cond in enumerate(self._conditions):
            if str(userdata.message) == str(cond):
                return self._outcomes[i]
        return self._outcomes[-1]