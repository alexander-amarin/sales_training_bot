# analytics.py
# AI module for analyzing sales-training conversations and generating reports.

from openai import AsyncOpenAI

from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

ANALYTICS_PROMPT = (
"Ты — AI-коуч по продажам недвижимости. "
"Тебе передают диалог между риелтором (role=user) и владельцем "
"недвижимости (role=assistant). "
"Проанализируй работу риелтора. "

"Шкала оценок: "
"0–40 = слабо, "
"41–70 = средне, "
"71–85 = хорошо, "
"86–100 = отлично. "

"Будь объективным, строгим, но справедливым. "
"Не завышай оценки. "
"Штрафуй слабые разговоры. "

"Оцени следующие критерии: "
"качество начала разговора, "
"выявление потребностей, "
"качество вопросов, "
"работа с возражениями, "
"построение доверия, "
"попытка назначения встречи, "
"навыки переговоров, "
"а также итоговую общую оценку. "

"Отвечай строго в следующем формате и ни в чем от него не отклоняйся:\n\n"

"📊 Отчет по переговорам\n\n"
"Начало разговора: X%\n"
"Выявление потребностей: X%\n"
"Качество вопросов: X%\n"
"Работа с возражениями: X%\n"
"Построение доверия: X%\n"
"Попытка назначения встречи: X%\n"
"Навыки переговоров: X%\n\n"

"Итоговая оценка: X%\n\n"

"Сильные стороны:\n"
"- пункт 1\n"
"- пункт 2\n\n"

"Рекомендации:\n"
"- пункт 1\n"
"- пункт 2\n\n"

"Для разделов 'Сильные стороны' и 'Рекомендации' "
"всегда используй маркированный список с символом '-'. "
"Минимум 2 пункта в каждом разделе. "

"Отвечай только на русском языке."

)



async def generate_report(conversation_history) -> str:
    try:
        messages = [
            {"role": "system", "content": ANALYTICS_PROMPT}
        ]
        messages.extend(conversation_history)

        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Analytics Error: {e}")
        return "Ошибка генерации отчета"
