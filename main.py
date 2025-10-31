#!/usr/bin/env python3
"""
LinkedIn ML/DL Skills Analyzer - Main Script
Advanced RAG system using LangChain for analyzing LinkedIn profiles
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import argparse

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from linkedin_scraper import LinkedInScraper
from linkedin_rag_system import LinkedInRAGSystem
from config import Config

def setup_logging():
    """Setup comprehensive logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('linkedin_analyzer.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def check_environment():
    """Check if all required environment variables are set"""
    logger = logging.getLogger(__name__)
    
    config = Config()
    missing_vars = []
    
    if not config.GROQ_API_KEY and not config.OPENAI_API_KEY:
        missing_vars.append("GROQ_API_KEY or OPENAI_API_KEY")
        logger.warning("No API key found. LLM features will be disabled.")
    
    if not config.LINKEDIN_EMAIL or not config.LINKEDIN_PASSWORD:
        missing_vars.append("LINKEDIN_EMAIL and/or LINKEDIN_PASSWORD")
        logger.warning("LinkedIn credentials not found. Scraping features will be disabled.")
    
    if missing_vars:
        logger.info(f"Missing environment variables: {', '.join(missing_vars)}")
        logger.info("Please create a .env file with the required variables.")
    
    return len(missing_vars) == 0

def scrape_linkedin_profiles(csv_file: str, max_profiles: int = None) -> List[Dict[str, Any]]:
    """Scrape LinkedIn profiles from CSV file"""
    logger = logging.getLogger(__name__)
    
    try:
        # Read CSV file
        import pandas as pd
        df = pd.read_csv(csv_file, header=None)
        profile_urls = df[0].tolist()
        
        logger.info(f"Found {len(profile_urls)} LinkedIn URLs in {csv_file}")
        
        if max_profiles:
            profile_urls = profile_urls[:max_profiles]
            logger.info(f"Limiting to {max_profiles} profiles")
        
        # Initialize scraper
        scraper = LinkedInScraper()
        scraper.setup_driver()
        
        # Login to LinkedIn
        if not scraper.login_to_linkedin():
            logger.error("Failed to login to LinkedIn")
            return []
        
        # Scrape profiles
        logger.info("Starting profile scraping...")
        profiles = scraper.scrape_multiple_profiles(profile_urls)
        
        # Save results
        if profiles:
            output_file = f"scraped_profiles_{len(profiles)}.json"
            scraper.save_profiles(profiles, output_file)
            logger.info(f"Successfully scraped {len(profiles)} profiles. Saved to {output_file}")
        
        scraper.close()
        return profiles
        
    except Exception as e:
        logger.error(f"Error during LinkedIn scraping: {str(e)}")
        return []

def analyze_profiles(profiles: List[Dict[str, Any]], build_vector_store: bool = True) -> List[Dict[str, Any]]:
    """Analyze profiles using RAG system"""
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize RAG system
        logger.info("Initializing RAG system...")
        rag_system = LinkedInRAGSystem()
        
        # Build vector store if requested
        if build_vector_store:
            logger.info("Building vector store...")
            documents = rag_system.create_documents_from_profiles(profiles)
            rag_system.build_vector_store(documents)
            logger.info("Vector store built successfully")
        
        # Analyze profiles
        logger.info("Starting ML/DL skills analysis...")
        analyzed_profiles = rag_system.batch_analyze_profiles(profiles)
        
        logger.info(f"Analysis completed for {len(analyzed_profiles)} profiles")
        return analyzed_profiles
        
    except Exception as e:
        logger.error(f"Error during profile analysis: {str(e)}")
        return []

def generate_reports(analyzed_profiles: List[Dict[str, Any]], output_dir: str = "results"):
    """Generate comprehensive reports"""
    logger = logging.getLogger(__name__)
    
    try:
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize RAG system for reporting
        rag_system = LinkedInRAGSystem()
        
        # Save detailed results
        rag_system.save_analysis_results(analyzed_profiles, output_dir)
        
        # Generate summary report
        summary_report = rag_system.generate_summary_report(analyzed_profiles)
        
        # Save summary report
        summary_file = Path(output_dir) / "executive_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary_report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Reports generated and saved to {output_dir}")
        
        # Display summary
        display_summary(summary_report)
        
    except Exception as e:
        logger.error(f"Error generating reports: {str(e)}")

def display_summary(summary_report: Dict[str, Any]):
    """Display summary report in console"""
    print("\n" + "="*60)
    print("📊 LINKEDIN ML/DL SKILLS ANALYSIS SUMMARY")
    print("="*60)
    
    summary = summary_report.get('summary', {})
    
    print(f"\n📈 OVERVIEW:")
    print(f"   Total Profiles Analyzed: {summary.get('total_profiles_analyzed', 0)}")
    print(f"   Profiles with ML/DL Skills: {summary.get('profiles_with_ml_dl_skills', 0)}")
    print(f"   Profiles with ML/DL Certifications: {summary.get('profiles_with_ml_dl_certifications', 0)}")
    print(f"   Profiles with ML/DL Courses: {summary.get('profiles_with_ml_dl_courses', 0)}")
    print(f"   Average Confidence Score: {summary.get('average_confidence_score', 0):.3f}")
    print(f"   Percentage with ML/DL Expertise: {summary.get('percentage_with_ml_dl_expertise', 0):.1f}%")
    
    # Top profiles
    if summary_report.get('top_profiles'):
        print(f"\n🏆 TOP 5 PROFILES BY CONFIDENCE:")
        for i, profile in enumerate(summary_report['top_profiles'][:5], 1):
            print(f"   {i}. {profile.get('name', 'Unknown')} - {profile.get('headline', 'N/A')}")
            print(f"      Confidence: {profile.get('confidence_score', 0):.3f}")
            print(f"      Skills: {', '.join(profile.get('ml_dl_skills', []))}")
    
    # Insights
    if summary_report.get('insights'):
        print(f"\n💡 KEY INSIGHTS:")
        for insight in summary_report['insights']:
            print(f"   • {insight}")
    
    # Recommendations
    if summary_report.get('recommendations'):
        print(f"\n📝 RECOMMENDATIONS:")
        for rec in summary_report['recommendations']:
            print(f"   • {rec}")
    
    print("\n" + "="*60)

def run_complete_workflow(csv_file: str, max_profiles: int = None, skip_scraping: bool = False):
    """Run the complete workflow from scraping to analysis"""
    logger = logging.getLogger(__name__)
    
    logger.info("Starting LinkedIn ML/DL Skills Analysis Workflow")
    
    # Set environment variables for Groq API
    logger.info("Setting up environment variables...")
    os.environ['GROQ_API_KEY'] = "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"
    os.environ['LINKEDIN_EMAIL'] = "ajeebsagar1@gmail.com"
    # Password will be set by set_password.py script
    if not os.environ.get('LINKEDIN_PASSWORD'):
        logger.error("LinkedIn password not set. Please run set_password.py first.")
        return
    logger.info("Environment variables set successfully")
    
    # Check environment
    if not check_environment():
        logger.warning("Environment not fully configured. Some features may be disabled.")
    
    profiles = []
    
    # Step 1: Scrape profiles (if not skipped)
    if not skip_scraping:
        logger.info("Step 1: LinkedIn Profile Scraping")
        profiles = scrape_linkedin_profiles(csv_file, max_profiles)
        
        if not profiles:
            logger.error("No profiles scraped. Cannot continue with analysis.")
            return
    else:
        # Try to load existing profiles
        logger.info("Step 1: Loading existing profiles (skipping scraping)")
        existing_files = list(Path(".").glob("scraped_profiles_*.json"))
        
        if existing_files:
            # Load the most recent file
            latest_file = max(existing_files, key=lambda x: x.stat().st_mtime)
            logger.info(f"Loading profiles from {latest_file}")
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                profiles = json.load(f)
        else:
            logger.error("No existing profile files found. Please run scraping first.")
            return
    
    # Step 2: Analyze profiles
    logger.info("Step 2: Profile Analysis using RAG")
    analyzed_profiles = analyze_profiles(profiles)
    
    if not analyzed_profiles:
        logger.error("Profile analysis failed.")
        return
    
    # Step 3: Generate reports
    logger.info("Step 3: Report Generation")
    generate_reports(analyzed_profiles)
    
    logger.info("Workflow completed successfully!")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="LinkedIn ML/DL Skills Analyzer - Advanced RAG System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete workflow with 10 profiles
  python main.py jsr.csv --max-profiles 10
  
  # Skip scraping and analyze existing data
  python main.py jsr.csv --skip-scraping
  
  # Run with custom output directory
  python main.py jsr.csv --output-dir custom_results
        """
    )
    
    parser.add_argument(
        'csv_file',
        help='CSV file containing LinkedIn profile URLs'
    )
    
    parser.add_argument(
        '--max-profiles',
        type=int,
        help='Maximum number of profiles to process'
    )
    
    parser.add_argument(
        '--skip-scraping',
        action='store_true',
        help='Skip LinkedIn scraping and use existing data'
    )
    
    parser.add_argument(
        '--output-dir',
        default='results',
        help='Output directory for results (default: results)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    logger = setup_logging()
    
    # Check if CSV file exists
    if not Path(args.csv_file).exists():
        logger.error(f"CSV file not found: {args.csv_file}")
        sys.exit(1)
    
    try:
        # Run workflow
        run_complete_workflow(
            csv_file=args.csv_file,
            max_profiles=args.max_profiles,
            skip_scraping=args.skip_scraping
        )
        
    except KeyboardInterrupt:
        logger.info("Workflow interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Workflow failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
