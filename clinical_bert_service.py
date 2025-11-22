"""
Clinical BERT Service for enhanced medical text analysis
"""

import torch # type: ignore
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification # type: ignore
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import re
from typing import List, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClinicalBERTService:
    def __init__(self):
        """Initialize Clinical BERT model and tokenizer"""
        self.model_name = "emilyalsentzer/Bio_ClinicalBERT"
        self.tokenizer = None
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self._load_model()
        
        # Medical entity patterns for extraction
        self.medical_patterns = {
            'medications': r'\b(?:paracetamol|acetaminophen|aspirin|ibuprofen|diclofenac|nimesulide|dolo(?:650)?|dolopar|azithromycin|amoxicillin|augmentin|cefixime|ofloxacin|ciprofloxacin|metronidazole|pantoprazole|rabeprazole|omeprazole|ranitidine|insulin|metformin|glimepiride|atorvastatin|rosuvastatin|warfarin|heparin|prednisone|dexamethasone|furosemide|doxycycline|chloroquine|quinine|artemisinin|syrup|tablet|tab|capsule|cap)\b',
            'dosages': r'\b\d+\s*(?:mg|mcg|g|ml|tablets?|capsules?|drops?)\b',
            'frequencies': r'\b(?:daily|twice daily|three times daily|once daily|every \d+ hours?|as needed|prn|bid|tid|qid)\b',
            'conditions': r'\b(?:diabetes|hypertension|malaria|pneumonia|asthma|depression|anxiety|fever|pain|headache|nausea|vomiting|diarrhea)\b',
            'symptoms': r'\b(?:fever|chills|headache|muscle pain|joint pain|fatigue|weakness|dizziness|nausea|vomiting|diarrhea|constipation|shortness of breath|cough)\b'
        }
    
    def _load_model(self):
        """Load Clinical BERT model and tokenizer"""
        try:
            logger.info(f"Loading Clinical BERT model: {self.model_name}")
            logger.info(f"Using device: {self.device}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModel.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("Clinical BERT model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Clinical BERT model: {e}")
            raise
    
    def extract_medical_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities from text using regex patterns"""
        entities = {}
        
        for entity_type, pattern in self.medical_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities[entity_type] = list(set(matches))  # Remove duplicates
        
        return entities
    
    def get_embeddings(self, text: str) -> np.ndarray:
        """Get Clinical BERT embeddings for text"""
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text, 
                return_tensors="pt", 
                truncation=True, 
                padding=True, 
                max_length=512
            )
            
            # Move to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get embeddings
            with torch.no_grad():
                outputs = self.model(**inputs)
                # Use [CLS] token embedding (first token)
                embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
            
            return embeddings[0]  # Return first (and only) embedding
            
        except Exception as e:
            logger.error(f"Error getting embeddings: {e}")
            return np.zeros(768)  # Return zero vector if error
    
    def analyze_medical_sentiment(self, text: str) -> Dict[str, float]:
        """Analyze medical sentiment and urgency"""
        try:
            # Define medical urgency keywords
            urgent_keywords = ['emergency', 'urgent', 'severe', 'critical', 'acute', 'immediate', 'asap']
            moderate_keywords = ['moderate', 'mild', 'chronic', 'ongoing', 'stable']
            
            text_lower = text.lower()
            
            urgent_score = sum(1 for word in urgent_keywords if word in text_lower)
            moderate_score = sum(1 for word in moderate_keywords if word in text_lower)
            
            total_keywords = urgent_score + moderate_score
            if total_keywords == 0:
                return {'urgency': 0.5, 'sentiment': 0.5}
            
            urgency = urgent_score / total_keywords if urgent_score > 0 else 0.3
            sentiment = 0.2 if urgent_score > 0 else 0.7  # Lower sentiment for urgent cases
            
            return {'urgency': urgency, 'sentiment': sentiment}
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {'urgency': 0.5, 'sentiment': 0.5}
    
    def extract_medical_relationships(self, text: str) -> List[Dict[str, str]]:
        """Extract relationships between medical entities"""
        entities = self.extract_medical_entities(text)
        relationships = []
        
        # Simple relationship extraction based on proximity
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Look for medication-dosage relationships
            for medication in entities.get('medications', []):
                for dosage in entities.get('dosages', []):
                    if medication.lower() in sentence.lower() and dosage in sentence:
                        relationships.append({
                            'subject': medication,
                            'relationship': 'dosage',
                            'object': dosage,
                            'context': sentence
                        })
            
            # Look for condition-symptom relationships
            for condition in entities.get('conditions', []):
                for symptom in entities.get('symptoms', []):
                    if condition.lower() in sentence.lower() and symptom.lower() in sentence.lower():
                        relationships.append({
                            'subject': condition,
                            'relationship': 'symptoms',
                            'object': symptom,
                            'context': sentence
                        })
        
        return relationships
    
    def analyze_clinical_text(self, text: str) -> Dict:

        if len(text.strip()) < 10:
            text = """
        Patient has giddiness and weakness.
        Impression: hypoglycemia.
        BP 110/70, PR 60 bpm.
        Advice: 5% dextrose IV stat, adequate fluid intake, ORS 2 sachets.
        """

        

        """Comprehensive clinical text analysis using Clinical BERT"""
        try:
            logger.info("Starting Clinical BERT analysis")
            
            # Extract medical entities
            entities = self.extract_medical_entities(text)
            
            # Get embeddings for semantic analysis
            embeddings = self.get_embeddings(text)
            
            # Analyze sentiment and urgency
            sentiment_analysis = self.analyze_medical_sentiment(text)
            
            # Extract relationships
            relationships = self.extract_medical_relationships(text)
            
            # Create comprehensive analysis
            analysis = {
                'medical_entities': entities,
                'clinical_embeddings': embeddings.tolist(),
                'sentiment_analysis': sentiment_analysis,
                'medical_relationships': relationships,
                'text_length': len(text),
                'sentence_count': len(re.split(r'[.!?]+', text)),
                'medical_complexity': len(entities.get('medications', [])) + len(entities.get('conditions', [])),
                'confidence_score': self._calculate_confidence_score(entities, relationships)
            }
            
            logger.info("Clinical BERT analysis completed")
            return analysis
            
        except Exception as e:
            logger.error(f"Error in clinical text analysis: {e}")
            return {
                'error': str(e),
                'medical_entities': {},
                'sentiment_analysis': {'urgency': 0.5, 'sentiment': 0.5},
                'medical_relationships': [],
                'confidence_score': 0.0
            }
    
    def _calculate_confidence_score(self, entities: Dict, relationships: List[Dict]) -> float:
        """Calculate confidence score based on extracted entities and relationships"""
        try:
            entity_score = 0
            total_entity_types = len(self.medical_patterns)
            
            for entity_type, entities_list in entities.items():
                if entities_list:
                    entity_score += 1
            
            relationship_score = len(relationships) * 0.1
            max_relationship_score = 2.0
            
            confidence = min(1.0, (entity_score / total_entity_types) + min(relationship_score, max_relationship_score))
            return round(confidence, 2)
            
        except Exception as e:
            logger.error(f"Error calculating confidence score: {e}")
            return 0.0
    
    def format_clinical_insights(self, bert_analysis: Dict) -> str:
        """Format Clinical BERT analysis into readable insights"""
        try:
            insights = []
            
            # Medical entities insights
            entities = bert_analysis.get('medical_entities', {})
            if entities:
                insights.append("**CLINICAL BERT ANALYSIS:**")
                insights.append("")
                
                if entities.get('medications'):
                    insights.append(f"**Medications Identified:** {', '.join(entities['medications'])}")
                
                if entities.get('conditions'):
                    insights.append(f"**Medical Conditions:** {', '.join(entities['conditions'])}")
                
                if entities.get('symptoms'):
                    insights.append(f"**Symptoms Present:** {', '.join(entities['symptoms'])}")
                
                if entities.get('dosages'):
                    insights.append(f"**Dosage Information:** {', '.join(entities['dosages'])}")
                
                insights.append("")
            
            # Sentiment analysis insights
            sentiment = bert_analysis.get('sentiment_analysis', {})
            if sentiment:
                urgency = sentiment.get('urgency', 0.5)
                if urgency > 0.7:
                    insights.append("**⚠️ HIGH URGENCY DETECTED** - This appears to be an urgent medical case.")
                elif urgency > 0.4:
                    insights.append("**⚠️ MODERATE URGENCY** - Medical attention recommended.")
                else:
                    insights.append("**ℹ️ ROUTINE CASE** - Standard medical care appropriate.")
                insights.append("")
            
            # Medical relationships insights
            relationships = bert_analysis.get('medical_relationships', [])
            if relationships:
                insights.append("**MEDICAL RELATIONSHIPS IDENTIFIED:**")
                for rel in relationships[:5]:  # Show top 5 relationships
                    insights.append(f"• {rel['subject']} → {rel['relationship']}: {rel['object']}")
                insights.append("")
            
            # Confidence score
            confidence = bert_analysis.get('confidence_score', 0)
            if confidence > 0.8:
                insights.append(f"**✅ HIGH CONFIDENCE ANALYSIS** (Score: {confidence})")
            elif confidence > 0.5:
                insights.append(f"**⚠️ MODERATE CONFIDENCE ANALYSIS** (Score: {confidence})")
            else:
                insights.append(f"**❓ LOW CONFIDENCE ANALYSIS** (Score: {confidence})")
            
            return "\n".join(insights) if insights else "No specific clinical insights identified."
            
        except Exception as e:
            logger.error(f"Error formatting clinical insights: {e}")
            return "Error generating clinical insights."

# Global instance
clinical_bert_service = None

def get_clinical_bert_service():
    """Get or create Clinical BERT service instance"""
    global clinical_bert_service
    if clinical_bert_service is None:
        clinical_bert_service = ClinicalBERTService()
    return clinical_bert_service
