// Start the browser application by mounting App into the HTML root element.
// Import the shared stylesheet once for the application.
// React DOM package: createRoot attaches React rendering to a real browser DOM element.
import { createRoot } from "react-dom/client";
// Local root component: App composes the page that we mount in the browser.
import App from "./App";
// Local stylesheet: import it once so Vite includes Tailwind and shared page defaults.
import "./styles.css";

const root = document.getElementById("root");
if (!root) throw new Error("Missing application root");
createRoot(root).render(<App />);
