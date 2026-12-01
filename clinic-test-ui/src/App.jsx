import { useEffect, useState } from 'react';
import './App.css';

function App() {
  const [isChatOpen, setIsChatOpen] = useState(false);

  useEffect(() => {
    // Inject Font Awesome for icons
    const fontAwesome = document.createElement('link');
    fontAwesome.rel = 'stylesheet';
    fontAwesome.href = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css';
    document.head.appendChild(fontAwesome);

    // Inject Widget CSS
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'http://localhost:8000/static/widget.css';
    document.head.appendChild(link);

    // Set API key
    window.CLINIC_CHAT_CONFIG = { apiKey: "test-clinic-key-12345" };

    // Inject Widget JS
    const script = document.createElement('script');
    script.src = 'http://localhost:8000/static/widget.js';
    script.async = true;
    document.body.appendChild(script);

    return () => {
      document.head.removeChild(fontAwesome);
      document.head.removeChild(link);
      document.body.removeChild(script);
    };
  }, []);

  // This function will click the injected chat button when the user clicks "Book Now"
  const openChat = () => {
    const chatBtn = document.getElementById('dc-chat-btn');
    if (chatBtn) {
      chatBtn.click();
    }
  };

  return (
    <div className="clinic-site">
      {/* Modern Header */}
      <header className="header">
        <div className="logo">
          <i className="fa-solid fa-tooth"></i> Al-Shifa Dental
        </div>
        <nav>
          <a href="#services">Services</a>
          <a href="#about">About Us</a>
          <a href="#contact">Contact</a>
        </nav>
        <button className="header-btn" onClick={openChat}>Book Appointment</button>
      </header>

      {/* Hero Section */}
      <section className="hero">
        <div className="hero-content">
          <span className="badge">Welcome to Al-Shifa Clinic</span>
          <h1>Your Smile is Our <br /> Top Priority</h1>
          <p>Experience world-class dental care in Nouakchott. Our expert team is ready to give you the healthy, beautiful smile you deserve.</p>
          <div className="hero-buttons">
            <button className="primary-btn" onClick={openChat}>Book Online Now</button>
            <a href="tel:+22245252525" className="secondary-btn">
              <i className="fa-solid fa-phone"></i> +222 45 25 25 25
            </a>
          </div>
        </div>
        <div className="hero-image">
          {/* Placeholder image for the clinic */}
          <img src="https://images.unsplash.com/photo-1606811841689-23dfddce3e95?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80" alt="Dentist with patient" />
        </div>
      </section>

      {/* Services Section */}
      <section className="services" id="services">
        <h2>Our Specialized Services</h2>
        <p className="section-subtitle">We provide comprehensive dental care for the whole family.</p>
        
        <div className="cards">
          <div className="card">
            <div className="card-icon"><i className="fa-solid fa-stethoscope"></i></div>
            <h3>General Consultation</h3>
            <p>Complete check-up and personalized advice from our experts.</p>
            <span className="price">500 MRU</span>
          </div>
          
          <div className="card">
            <div className="card-icon"><i className="fa-solid fa-brush"></i></div>
            <h3>Teeth Cleaning</h3>
            <p>Professional scaling and polishing for a brighter, healthier smile.</p>
            <span className="price">2000 MRU</span>
          </div>
          
          <div className="card">
            <div className="card-icon"><i className="fa-solid fa-teeth"></i></div>
            <h3>Orthodontics</h3>
            <p>Braces and aligners to straighten your teeth perfectly.</p>
            <span className="price">On Quote</span>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <p>&copy; 2026 Al-Shifa Dental Clinic. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App;