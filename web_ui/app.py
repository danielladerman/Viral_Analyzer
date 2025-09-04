"""
Flask Web UI for the Database-Driven Viral Content Analyzer
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import sys
import os
import logging

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.db_scraper import DatabaseInstagramScraper
from agents.db_analyzer import DatabasePatternAnalyzer  
from agents.db_script_generator import DatabaseScriptGenerator
from database import db_manager, Creator, Post, Pattern, ScriptGeneration
from sqlalchemy import desc

app = Flask(__name__)
CORS(app)  # Enable CORS for API requests

# Configure logging
logging.basicConfig(level=logging.INFO)

# Initialize agents
scraper = DatabaseInstagramScraper()
analyzer = DatabasePatternAnalyzer()
generator = DatabaseScriptGenerator()

@app.route('/')
def index():
    """Homepage with system overview"""
    
    # Get database stats
    stats = scraper.get_database_stats()
    
    return render_template('index.html', stats=stats)

@app.route('/scrape')
def scrape_page():
    """Page for scraping new creators"""
    return render_template('scrape.html')

@app.route('/api/scrape', methods=['POST'])
def api_scrape():
    """API endpoint to scrape a creator"""
    
    data = request.get_json()
    username = data.get('username', '').replace('@', '').replace('https://www.instagram.com/', '').replace('/', '')
    max_posts = int(data.get('max_posts', 10))
    niche = data.get('niche', 'unknown')
    
    if not username:
        return jsonify({'error': 'Username is required'}), 400
    
    try:
        # Start scraping
        posts_added = scraper.scrape_and_store_posts(username, max_posts, niche)
        
        return jsonify({
            'success': True,
            'username': username,
            'posts_added': posts_added,
            'message': f'Successfully scraped {posts_added} new posts from @{username}'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze')  
def analyze_page():
    """Page for running analysis"""
    
    # Get current database stats for display
    session = db_manager.get_session()
    try:
        creators = session.query(Creator).all()
        total_posts = session.query(Post).count()
        viral_posts = session.query(Post).filter_by(is_viral=True).count()
        
        return render_template('analyze.html', 
                             creators=creators,
                             total_posts=total_posts,
                             viral_posts=viral_posts)
    finally:
        session.close()

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint to run cross-creator analysis"""
    
    data = request.get_json()
    min_posts = int(data.get('min_posts_per_creator', 5))
    
    try:
        # Run cross-creator analysis
        results = analyzer.analyze_cross_creator_patterns(min_posts)
        
        if not results:
            return jsonify({'error': 'Analysis failed'}), 500
        
        return jsonify({
            'success': True,
            'results': results,
            'message': 'Cross-creator analysis completed successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate')
def generate_page():
    """Page for generating viral scripts"""
    
    # Get recent generations for display
    history = generator.get_generation_history(limit=5)
    
    return render_template('generate.html', history=history)

@app.route('/api/generate', methods=['POST'])
def api_generate():
    """API endpoint to generate viral scripts"""
    
    data = request.get_json()
    user_idea = data.get('user_idea', '')
    target_niche = data.get('target_niche', '')
    style_preference = data.get('style_preference', '')
    
    if not user_idea:
        return jsonify({'error': 'User idea is required'}), 400
    
    try:
        # Generate viral script
        result = generator.generate_viral_script(
            user_idea=user_idea,
            target_niche=target_niche if target_niche else None,
            style_preference=style_preference if style_preference else None
        )
        
        if 'error' in result:
            return jsonify({'error': result['error']}), 500
        
        return jsonify({
            'success': True,
            'result': result,
            'message': 'Viral script generated successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generation/<int:generation_id>')
def api_generation_details(generation_id):
    """Get details of a specific script generation"""
    
    try:
        details = generator.get_generation_details(generation_id)
        
        if 'error' in details:
            return jsonify(details), 404
        
        return jsonify(details)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/database')
def database_page():
    """Page showing database overview"""
    
    session = db_manager.get_session()
    try:
        # Get database statistics
        creators = session.query(Creator).order_by(desc(Creator.last_scraped)).limit(10).all()
        recent_posts = session.query(Post).join(Creator).order_by(desc(Post.scraped_at)).limit(10).all()
        top_patterns = session.query(Pattern).order_by(desc(Pattern.effectiveness_score)).limit(5).all()
        
        # Get creators with post counts
        creator_stats = []
        for creator in creators:
            posts_count = session.query(Post).filter_by(creator_id=creator.id).count()
            viral_count = session.query(Post).filter_by(creator_id=creator.id, is_viral=True).count()
            
            creator_stats.append({
                'creator': creator,
                'posts_count': posts_count,
                'viral_count': viral_count
            })
        
        return render_template('database.html',
                             creator_stats=creator_stats,
                             recent_posts=recent_posts,
                             top_patterns=top_patterns)
    finally:
        session.close()

@app.route('/posts')
def posts_page():
    """Page showing all posts with filtering options"""
    
    session = db_manager.get_session()
    try:
        # Get filter parameters
        creator_filter = request.args.get('creator', '')
        niche_filter = request.args.get('niche', '')
        sort_by = request.args.get('sort', 'scraped_at')  # Default sort by scraped date
        order = request.args.get('order', 'desc')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        # Build query
        query = session.query(Post).join(Creator)
        
        # Apply filters
        if creator_filter:
            query = query.filter(Creator.username.ilike(f'%{creator_filter}%'))
        
        if niche_filter:
            query = query.filter(Creator.niche == niche_filter)
        
        # Apply sorting
        if sort_by == 'engagement_rate':
            sort_column = Post.engagement_rate
        elif sort_by == 'likes':
            sort_column = Post.likes  
        elif sort_by == 'comments':
            sort_column = Post.comments
        elif sort_by == 'views':
            sort_column = Post.views
        elif sort_by == 'creator':
            sort_column = Creator.username
        else:
            sort_column = Post.scraped_at
        
        if order == 'desc':
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(sort_column)
        
        # Pagination
        total_posts = query.count()
        posts = query.offset((page - 1) * per_page).limit(per_page).all()
        
        # Get available creators and niches for filter dropdowns
        creators = session.query(Creator.username).distinct().all()
        niches = session.query(Creator.niche).distinct().all()
        
        # Calculate pagination info
        total_pages = (total_posts + per_page - 1) // per_page
        has_prev = page > 1
        has_next = page < total_pages
        
        return render_template('posts.html',
                             posts=posts,
                             creators=[c.username for c in creators],
                             niches=[n.niche for n in niches if n.niche],
                             current_creator=creator_filter,
                             current_niche=niche_filter,
                             current_sort=sort_by,
                             current_order=order,
                             current_page=page,
                             per_page=per_page,
                             total_posts=total_posts,
                             total_pages=total_pages,
                             has_prev=has_prev,
                             has_next=has_next)
    finally:
        session.close()

@app.route('/api/stats')
def api_stats():
    """API endpoint for database statistics"""
    
    stats = scraper.get_database_stats()
    
    # Add more detailed stats
    session = db_manager.get_session()
    try:
        # Recent activity
        recent_generations = session.query(ScriptGeneration).order_by(
            desc(ScriptGeneration.created_at)
        ).limit(5).all()
        
        stats['recent_activity'] = {
            'recent_generations_count': len(recent_generations),
            'last_generation': recent_generations[0].created_at.isoformat() if recent_generations else None
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/creator/<int:creator_id>', methods=['DELETE'])
def api_delete_creator(creator_id):
    """API endpoint to delete a creator and all associated posts"""
    
    session = db_manager.get_session()
    try:
        # Get the creator
        creator = session.query(Creator).filter_by(id=creator_id).first()
        
        if not creator:
            return jsonify({'error': 'Creator not found'}), 404
        
        username = creator.username
        
        # Check if creator has posts
        posts_count = session.query(Post).filter_by(creator_id=creator_id).count()
        
        if posts_count > 0:
            return jsonify({'error': f'Cannot delete creator @{username} - has {posts_count} posts. Only empty creators can be deleted.'}), 400
        
        # Delete the creator
        session.delete(creator)
        session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully deleted creator @{username}'
        })
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

if __name__ == '__main__':
    # Ensure database is set up
    db_manager.create_all_tables()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5001)