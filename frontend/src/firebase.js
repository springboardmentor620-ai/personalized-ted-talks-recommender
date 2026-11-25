import { initializeApp } from "firebase/app";
import {
  getAuth,
  GoogleAuthProvider
} from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyBSiVV1nt5dTxGsQlZp5-S63GXBhAzufiU",
  authDomain: "ted-ai-recommender.firebaseapp.com",
  projectId: "ted-ai-recommender",
  storageBucket: "ted-ai-recommender.firebasestorage.app",
  messagingSenderId: "581222902325",
  appId: "1:581222902325:web:12a2ee7f22a7bb5b00df7c"
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth(app);

export const googleProvider = new GoogleAuthProvider();