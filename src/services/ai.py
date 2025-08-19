"""
AI service for task analysis using OpenAI/ChatGPT
"""
import json
from typing import Dict, List, Any
from datetime import datetime, date

from ..core.settings import settings

# Try to import OpenAI, but handle gracefully if not available
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class AIService:
    """Service for AI-powered task analysis"""
    
    def __init__(self):
        self.has_api_key = settings.has_openai_api
        if self.has_api_key and OPENAI_AVAILABLE:
            openai.api_key = settings.openai_api_key
    
    def analyze_tasks(self, tasks_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze tasks and provide insights"""
        if self.has_api_key and OPENAI_AVAILABLE:
            return self._analyze_with_openai(tasks_data)
        else:
            return self._generate_stub_analysis(tasks_data)
    
    def _analyze_with_openai(self, tasks_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze tasks using OpenAI API"""
        try:
            # Prepare task summary for AI
            task_summary = self._prepare_task_summary(tasks_data)
            
            prompt = f"""
            Aşağıdaki görev listesini analiz et ve Türkçe olarak şu konularda öneriler ver:
            
            1. Önceliklendirme önerileri
            2. Zaman planlama önerileri  
            3. Motivasyon ve verimlilik ipuçları
            4. Risk analizi (gecikme riski olan görevler)
            
            Görevler:
            {task_summary}
            
            Lütfen sonucu JSON formatında döndür:
            {{
                "prioritization": "önceliklendirme önerileri",
                "time_planning": "zaman planlama önerileri",
                "motivation": "motivasyon ipuçları",
                "risk_analysis": "risk analizi"
            }}
            """
            
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Sen bir verimlilik uzmanısın. Görev yönetimi konusunda pratik ve uygulanabilir öneriler veriyorsun."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # If JSON parsing fails, return content as text
                return {
                    "prioritization": content,
                    "time_planning": "API yanıtı beklenmeyen formatta.",
                    "motivation": "Lütfen tekrar deneyin.",
                    "risk_analysis": ""
                }
                
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._generate_stub_analysis(tasks_data)
    
    def _generate_stub_analysis(self, tasks_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate stub analysis when API is not available"""
        total_tasks = len(tasks_data)
        completed_tasks = len([t for t in tasks_data if t.get('completed', False)])
        pending_tasks = total_tasks - completed_tasks
        
        # Count overdue tasks
        today = date.today()
        overdue_tasks = []
        high_priority_tasks = []
        
        for task in tasks_data:
            if task.get('target_date') and not task.get('completed', False):
                target_date = task['target_date']
                if isinstance(target_date, str):
                    try:
                        target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
                    except:
                        continue
                
                if target_date < today:
                    overdue_tasks.append(task['title'])
            
            if task.get('priority') == 'high':
                high_priority_tasks.append(task['title'])
        
        return {
            "prioritization": f"""
📊 Görev Durumu Analizi:
• Toplam {total_tasks} görev
• {completed_tasks} tamamlandı, {pending_tasks} bekliyor
• {len(overdue_tasks)} görev gecikmiş
• {len(high_priority_tasks)} yüksek öncelikli görev

🎯 Önceliklendirme Önerileri:
• Önce gecikmiş görevleri tamamlayın
• Yüksek öncelikli görevlere odaklanın
• Kısa vadeli görevleri günlük rutininize dahil edin
• Uzun vadeli görevleri haftalık planınıza yerleştirin
            """.strip(),
            
            "time_planning": f"""
⏰ Zaman Yönetimi Önerileri:
• Günde 2-3 önemli görevi hedefleyin
• Büyük görevleri alt görevlere bölün
• Benzer görevleri gruplandırın
• Sabah en zor görevlerle başlayın
• Öğleden sonra rutin görevleri yapın
            """.strip(),
            
            "motivation": f"""
💪 Motivasyon İpuçları:
• Her tamamlanan görev için kendinizi ödüllendirin
• İlerlemenizi görselleştirin
• Küçük başarıları kutlayın
• Günlük hedefler belirleyin
• Başarısızlıkları öğrenme fırsatı olarak görün
• Mola vermeyi unutmayın
            """.strip(),
            
            "risk_analysis": f"""
⚠️ Risk Analizi:
• {len(overdue_tasks)} gecikmiş görev acil müdahale gerektiriyor
• Yüksek öncelikli görevler: {', '.join(high_priority_tasks[:3]) if high_priority_tasks else 'Yok'}
• Hedef tarihi yaklaşan görevleri kontrol edin
• Çok fazla görev aynı tarihe planlanmışsa yeniden düzenleyin
            """.strip()
        }
    
    def _prepare_task_summary(self, tasks_data: List[Dict[str, Any]]) -> str:
        """Prepare a summary of tasks for AI analysis"""
        summary_lines = []
        
        for i, task in enumerate(tasks_data[:10], 1):  # Limit to first 10 tasks
            status = "✅" if task.get('completed', False) else "⏳"
            priority = task.get('priority', 'medium')
            duration = task.get('duration', 'short')
            target_date = task.get('target_date', 'Belirtilmemiş')
            
            summary_lines.append(
                f"{i}. {status} {task.get('title', 'Başlıksız')} "
                f"(Öncelik: {priority}, Süre: {duration}, Hedef: {target_date})"
            )
        
        if len(tasks_data) > 10:
            summary_lines.append(f"... ve {len(tasks_data) - 10} görev daha")
        
        return "\n".join(summary_lines)
    
    def suggest_task_breakdown(self, task_title: str, task_description: str = "") -> List[str]:
        """Suggest subtasks for a given task"""
        if self.has_api_key and OPENAI_AVAILABLE:
            return self._suggest_breakdown_with_openai(task_title, task_description)
        else:
            return self._suggest_breakdown_stub(task_title, task_description)
    
    def _suggest_breakdown_with_openai(self, task_title: str, task_description: str) -> List[str]:
        """Suggest subtasks using OpenAI"""
        try:
            prompt = f"""
            Şu görevi alt görevlere böl:
            Başlık: {task_title}
            Açıklama: {task_description}
            
            3-5 pratik alt görev öner. Her satırda bir alt görev olsun.
            """
            
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            subtasks = [line.strip() for line in content.split('\n') if line.strip()]
            return subtasks[:5]  # Limit to 5 subtasks
            
        except Exception as e:
            print(f"OpenAI subtask suggestion error: {e}")
            return self._suggest_breakdown_stub(task_title, task_description)
    
    def _suggest_breakdown_stub(self, task_title: str, task_description: str) -> List[str]:
        """Generate stub subtask suggestions"""
        return [
            "Görevi planla ve araştır",
            "Gerekli kaynakları topla",
            "Ana işi gerçekleştir",
            "Sonuçları kontrol et",
            "Görevi tamamla ve kaydet"
        ]

# Global AI service instance
ai_service = AIService()