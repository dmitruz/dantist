import { site } from "../config/site";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer__inner">
        <p>© {new Date().getFullYear()} {site.name}</p>
        <div className="footer__social">
          <a href="https://www.facebook.com/alina.ruzytska" target="_blank" rel="noopener noreferrer">Facebook</a>
          <a href="https://www.instagram.com/britanovaalinadentist/" target="_blank" rel="noopener noreferrer">Instagram</a>
          <a href="https://t.me/+380675834858" target="_blank" rel="noopener noreferrer">Telegram</a>
        </div>
      </div>
    </footer>
  );
}
