"""
Document processors for extracting and formatting content from different models
"""
from typing import Dict, List, Any
from django.contrib.contenttypes.models import ContentType


class BaseDocumentProcessor:
    """Base class for document processors"""
    
    def __init__(self, model_class):
        self.model_class = model_class
        self.content_type = ContentType.objects.get_for_model(model_class)
    
    def get_all_documents(self):
        """Get all documents from the model"""
        return self.model_class.objects.all()
    
    def extract_text(self, obj) -> str:
        """Extract text content from the object. Override in subclasses."""
        raise NotImplementedError
    
    def extract_metadata(self, obj) -> Dict[str, Any]:
        """Extract metadata from the object. Override in subclasses."""
        raise NotImplementedError
    
    def get_title(self, obj) -> str:
        """Get title from the object. Override in subclasses."""
        raise NotImplementedError
    
    def process_document(self, obj) -> Dict[str, Any]:
        """Process a single document and return structured data"""
        return {
            'object': obj,
            'content_type': self.content_type,
            'object_id': obj.id,
            'title': self.get_title(obj),
            'content': self.extract_text(obj),
            'metadata': self.extract_metadata(obj)
        }


class PublicationProcessor(BaseDocumentProcessor):
    """Processor for Publication model"""
    
    def get_title(self, pub) -> str:
        return pub.title
    
    def extract_text(self, pub) -> str:
        """Extract text from publication"""
        parts = [pub.title]
        
        # Add authors
        if hasattr(pub, 'authors'):
            authors = pub.authors.all()
            if authors:
                author_names = [f"{a.first_name} {a.last_name}" for a in authors]
                parts.append(f"Authors: {', '.join(author_names)}")
        
        # Add book title
        if pub.book_title:
            parts.append(f"Published in: {pub.book_title}")
        
        # Add abstract if available
        if hasattr(pub, 'abstract') and pub.abstract:
            parts.append(f"Abstract: {pub.abstract}")
        
        # Add keywords
        if hasattr(pub, 'keywords'):
            keywords = pub.keywords.all()
            if keywords:
                keyword_list = [k.keyword for k in keywords]
                parts.append(f"Keywords: {', '.join(keyword_list)}")
        
        return "\n\n".join(parts)
    
    def extract_metadata(self, pub) -> Dict[str, Any]:
        """Extract metadata from publication"""
        metadata = {
            'type': 'publication',
            'date': str(pub.date) if hasattr(pub, 'date') and pub.date else None,
            'venue_type': pub.pub_venue_type if hasattr(pub, 'pub_venue_type') else None,
            'peer_reviewed': pub.peer_reviewed if hasattr(pub, 'peer_reviewed') else None,
        }
        
        # Add authors
        if hasattr(pub, 'authors'):
            authors = pub.authors.all()
            metadata['authors'] = [f"{a.first_name} {a.last_name}" for a in authors]
        
        # Add projects
        if hasattr(pub, 'projects'):
            projects = pub.projects.all()
            metadata['projects'] = [p.name for p in projects]
        
        # Add keywords
        if hasattr(pub, 'keywords'):
            keywords = pub.keywords.all()
            metadata['keywords'] = [k.keyword for k in keywords]
        
        # Add URL
        if hasattr(pub, 'pdf_file') and pub.pdf_file:
            metadata['pdf_url'] = pub.pdf_file.url if hasattr(pub.pdf_file, 'url') else str(pub.pdf_file)
        
        return metadata


class TalkProcessor(BaseDocumentProcessor):
    """Processor for Talk model"""
    
    def get_title(self, talk) -> str:
        return talk.title
    
    def extract_text(self, talk) -> str:
        """Extract text from talk"""
        parts = [talk.title]
        
        # Add speakers
        if hasattr(talk, 'speakers'):
            speakers = talk.speakers.all()
            if speakers:
                speaker_names = [f"{s.first_name} {s.last_name}" for s in speakers]
                parts.append(f"Speakers: {', '.join(speaker_names)}")
        
        # Add venue
        if hasattr(talk, 'venue') and talk.venue:
            parts.append(f"Venue: {talk.venue}")
        
        # Add abstract if available
        if hasattr(talk, 'abstract') and talk.abstract:
            parts.append(f"Abstract: {talk.abstract}")
        
        # Add keywords
        if hasattr(talk, 'keywords'):
            keywords = talk.keywords.all()
            if keywords:
                keyword_list = [k.keyword for k in keywords]
                parts.append(f"Keywords: {', '.join(keyword_list)}")
        
        return "\n\n".join(parts)
    
    def extract_metadata(self, talk) -> Dict[str, Any]:
        """Extract metadata from talk"""
        metadata = {
            'type': 'talk',
            'date': str(talk.date) if hasattr(talk, 'date') and talk.date else None,
            'venue': talk.venue if hasattr(talk, 'venue') else None,
        }
        
        # Add speakers
        if hasattr(talk, 'speakers'):
            speakers = talk.speakers.all()
            metadata['speakers'] = [f"{s.first_name} {s.last_name}" for s in speakers]
        
        # Add keywords
        if hasattr(talk, 'keywords'):
            keywords = talk.keywords.all()
            metadata['keywords'] = [k.keyword for k in keywords]
        
        return metadata


class NewsProcessor(BaseDocumentProcessor):
    """Processor for News model"""
    
    def get_title(self, news) -> str:
        return news.title if hasattr(news, 'title') else news.headline
    
    def extract_text(self, news) -> str:
        """Extract text from news"""
        parts = []
        
        if hasattr(news, 'title'):
            parts.append(news.title)
        elif hasattr(news, 'headline'):
            parts.append(news.headline)
        
        if hasattr(news, 'content') and news.content:
            parts.append(news.content)
        elif hasattr(news, 'description') and news.description:
            parts.append(news.description)
        
        return "\n\n".join(parts)
    
    def extract_metadata(self, news) -> Dict[str, Any]:
        """Extract metadata from news"""
        metadata = {
            'type': 'news',
            'date': str(news.date) if hasattr(news, 'date') and news.date else None,
        }
        
        if hasattr(news, 'url') and news.url:
            metadata['url'] = news.url
        
        return metadata


class ProjectProcessor(BaseDocumentProcessor):
    """Processor for Project model"""
    
    def get_title(self, project) -> str:
        return project.name
    
    def extract_text(self, project) -> str:
        """Extract text from project"""
        parts = [project.name]
        
        if hasattr(project, 'about') and project.about:
            parts.append(f"About: {project.about}")
        
        # Add keywords
        if hasattr(project, 'keywords'):
            keywords = project.keywords.all()
            if keywords:
                keyword_list = [k.keyword for k in keywords]
                parts.append(f"Keywords: {', '.join(keyword_list)}")
        
        # Add team members
        if hasattr(project, 'members'):
            members = project.members.all()
            if members:
                member_names = [f"{m.first_name} {m.last_name}" for m in members]
                parts.append(f"Team: {', '.join(member_names)}")
        
        return "\n\n".join(parts)
    
    def extract_metadata(self, project) -> Dict[str, Any]:
        """Extract metadata from project"""
        metadata = {
            'type': 'project',
            'short_name': project.short_name if hasattr(project, 'short_name') else None,
            'start_date': str(project.start_date) if hasattr(project, 'start_date') and project.start_date else None,
            'end_date': str(project.end_date) if hasattr(project, 'end_date') and project.end_date else None,
        }
        
        # Add keywords
        if hasattr(project, 'keywords'):
            keywords = project.keywords.all()
            metadata['keywords'] = [k.keyword for k in keywords]
        
        return metadata


class PersonProcessor(BaseDocumentProcessor):
    """Processor for Person model"""
    
    def get_title(self, person) -> str:
        return f"{person.first_name} {person.last_name}"
    
    def extract_text(self, person) -> str:
        """Extract text from person"""
        parts = [f"{person.first_name} {person.last_name}"]
        
        if hasattr(person, 'bio') and person.bio:
            parts.append(f"Bio: {person.bio}")
        
        if hasattr(person, 'position') and person.position:
            parts.append(f"Position: {person.position}")
        
        if hasattr(person, 'email') and person.email:
            parts.append(f"Email: {person.email}")
        
        return "\n\n".join(parts)
    
    def extract_metadata(self, person) -> Dict[str, Any]:
        """Extract metadata from person"""
        metadata = {
            'type': 'person',
            'email': person.email if hasattr(person, 'email') else None,
            'personal_website': person.personal_website if hasattr(person, 'personal_website') else None,
            'github': person.github if hasattr(person, 'github') else None,
        }
        
        return metadata


def get_processor(model_name: str) -> BaseDocumentProcessor:
    """Factory function to get the appropriate processor for a model"""
    from website.models import Publication, Talk, News, Project, Person
    
    processors = {
        'publication': (Publication, PublicationProcessor),
        'talk': (Talk, TalkProcessor),
        'news': (News, NewsProcessor),
        'project': (Project, ProjectProcessor),
        'person': (Person, PersonProcessor),
    }
    
    if model_name.lower() not in processors:
        raise ValueError(f"No processor found for model: {model_name}")
    
    model_class, processor_class = processors[model_name.lower()]
    return processor_class(model_class)


def get_all_processors() -> List[BaseDocumentProcessor]:
    """Get all available processors"""
    from website.models import Publication, Talk, News, Project, Person
    
    return [
        PublicationProcessor(Publication),
        TalkProcessor(Talk),
        NewsProcessor(News),
        ProjectProcessor(Project),
        PersonProcessor(Person),
    ]
