import { useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";

import { StatusBar } from "expo-status-bar";
import { translateText } from "../services/translation";

export default function Index() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [inputText, setInputText] = useState("");
  const [original, setOriginal] = useState("");
  const [translation, setTranslation] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  async function handleTranslate() {
    setErrorMessage("");
    setTranslation("");
    setOriginal("");

    if (!username.trim() || !password) {
      setErrorMessage("Authentification : saisis ton nom d'utilisateur et ton mot de passe.");
      return;
    }

    if (!inputText.trim()) {
      setErrorMessage("Texte manquant : saisis un texte à traduire.");
      return;
    }

    if (inputText.length > 5000) {
      setErrorMessage("Texte trop long : le texte ne doit pas dépasser 5000 caractères.");
      return;
    }

    setLoading(true);

    try {
      const result = await translateText(
        inputText.trim(),
        username.trim(),
        password
      );

      setOriginal(result.original);
      setTranslation(result.translation);
    } catch (error) {
      setErrorMessage(
        error instanceof Error ? error.message : "Une erreur inconnue est survenue."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <KeyboardAvoidingView
      style={styles.screen}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <StatusBar style="light" />

      <ScrollView
        contentContainerStyle={styles.container}
        keyboardShouldPersistTaps="handled"
      >
        <View style={styles.header}>
          <Text style={styles.logo}>دارجة</Text>
          <Text style={styles.title}>Darija Translator</Text>
          <Text style={styles.subtitle}>
            Traduisez vos textes en darija marocaine
          </Text>
        </View>

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Authentification</Text>

          <Text style={styles.label}>Nom d'utilisateur</Text>
          <TextInput
            style={styles.input}
            placeholder="Ton nom d'utilisateur"
            placeholderTextColor="#8A94A6"
            value={username}
            onChangeText={setUsername}
            autoCapitalize="none"
            autoCorrect={false}
          />

          <Text style={styles.label}>Mot de passe</Text>
          <TextInput
            style={styles.input}
            placeholder="Ton mot de passe"
            placeholderTextColor="#8A94A6"
            value={password}
            onChangeText={setPassword}
            secureTextEntry
            autoCapitalize="none"
          />
        </View>

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Texte à traduire</Text>

          <TextInput
            style={styles.textArea}
            placeholder="Écris ton texte ici..."
            placeholderTextColor="#8A94A6"
            value={inputText}
            onChangeText={setInputText}
            multiline
            textAlignVertical="top"
            maxLength={5000}
          />

          <Text style={styles.counter}>
            {inputText.length} / 5000 caractères
          </Text>

          <Pressable
            style={({ pressed }) => [
              styles.button,
              (loading || pressed) && styles.buttonPressed,
              loading && styles.buttonDisabled,
            ]}
            onPress={handleTranslate}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <Text style={styles.buttonText}>Traduire en Darija</Text>
            )}
          </Pressable>

          {errorMessage ? (
            <Text style={styles.errorText}>{errorMessage}</Text>
          ) : null}
        </View>

        {!!(original || translation) && (
          <View style={styles.card}>
            <Text style={styles.sectionTitle}>Résultat</Text>

            <Text style={styles.resultLabel}>Texte original</Text>
            <Text style={styles.resultText}>{original}</Text>

            <View style={styles.separator} />

            <Text style={styles.resultLabel}>Traduction en Darija</Text>
            <Text style={styles.darijaText}>{translation}</Text>
          </View>
        )}

        <Text style={styles.footer}>
          Propulsé par Gemini AI · Jakarta REST API
        </Text>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: "#F1F5F9",
  },
  container: {
    padding: 20,
    paddingTop: 55,
    paddingBottom: 40,
  },
  header: {
    alignItems: "center",
    marginBottom: 28,
  },
  logo: {
    fontSize: 38,
    fontWeight: "bold",
    color: "#0F766E",
    marginBottom: 8,
  },
  title: {
    fontSize: 26,
    fontWeight: "bold",
    color: "#172554",
  },
  subtitle: {
    fontSize: 14,
    color: "#64748B",
    marginTop: 8,
    textAlign: "center",
  },
  card: {
    backgroundColor: "#FFFFFF",
    borderRadius: 18,
    padding: 20,
    marginBottom: 18,
    elevation: 3,
    shadowColor: "#000000",
    shadowOpacity: 0.06,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 3 },
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: "bold",
    color: "#172554",
    marginBottom: 18,
  },
  label: {
    fontSize: 14,
    fontWeight: "600",
    color: "#334155",
    marginBottom: 8,
  },
  input: {
    height: 48,
    borderWidth: 1,
    borderColor: "#CBD5E1",
    borderRadius: 10,
    paddingHorizontal: 12,
    fontSize: 15,
    color: "#172554",
    marginBottom: 16,
    backgroundColor: "#F8FAFC",
  },
  textArea: {
    minHeight: 130,
    borderWidth: 1,
    borderColor: "#CBD5E1",
    borderRadius: 10,
    padding: 12,
    fontSize: 15,
    color: "#172554",
    backgroundColor: "#F8FAFC",
  },
  counter: {
    textAlign: "right",
    color: "#64748B",
    fontSize: 12,
    marginTop: 8,
    marginBottom: 16,
  },
  button: {
    backgroundColor: "#0F766E",
    paddingVertical: 15,
    borderRadius: 12,
    alignItems: "center",
  },
  buttonPressed: {
    opacity: 0.8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: "#FFFFFF",
    fontSize: 16,
    fontWeight: "bold",
  },
  resultLabel: {
    fontSize: 14,
    fontWeight: "bold",
    color: "#64748B",
    marginBottom: 8,
  },
  resultText: {
    fontSize: 15,
    color: "#334155",
    lineHeight: 23,
  },
  darijaText: {
    fontSize: 19,
    color: "#0F766E",
    lineHeight: 32,
    textAlign: "right",
  },
  separator: {
    height: 1,
    backgroundColor: "#E2E8F0",
    marginVertical: 18,
  },
  errorText: {
    color: "#B91C1C",
    fontSize: 14,
    marginTop: 12,
    textAlign: "center",
  },
  footer: {
    textAlign: "center",
    color: "#94A3B8",
    fontSize: 12,
    marginTop: 8,
  },
});