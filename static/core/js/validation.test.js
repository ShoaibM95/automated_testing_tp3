const {
  isFilled,
  isValidEmail,
  isValidPhoneNumber,
  isFieldValid,
  getErrorMessage,
} = require("./validation");

function makeField({ value = "", type = "text", required = false } = {}) {
  return {
    value,
    type,
    dataset: {
      required: required ? "true" : "false",
    },
  };
}

describe("isFilled", () => {
  test("returns false for an empty string", () => {
    expect(isFilled("")).toBe(false);
  });

  test("returns true for a non-empty string", () => {
    expect(isFilled("Something!")).toBe(true);
  });

  test("returns false for a whitespace-only string", () => {
    expect(isFilled(" ")).toBe(false);
  });
});

describe("isValidEmail", () => {
  test("returns true for a valid email", () => {
    expect(isValidEmail("bob@example.com")).toBe(true);
  });

  test("returns false for an invalid email", () => {
    expect(isValidEmail("bob")).toBe(false);
  });
});

describe("isValidPhoneNumber", () => {
  test("returns true for plain digits", () => {
    expect(isValidPhoneNumber("0612345678")).toBe(true);
  });

  test("returns true for international prefix", () => {
    expect(isValidPhoneNumber("+33 6 12 34 56 78")).toBe(true);
  });

  test("returns false for letters", () => {
    expect(isValidPhoneNumber("06ABCD")).toBe(false);
  });
});

describe("isFieldValid", () => {
  test("returns false for required empty field", () => {
    const field = makeField({ value: "", type: "text", required: true });
    expect(isFieldValid(field)).toBe(false);
  });

  test("returns false for invalid email", () => {
    const field = makeField({ value: "bob", type: "email", required: true });
    expect(isFieldValid(field)).toBe(false);
  });

  test("returns false for invalid phone", () => {
    const field = makeField({ value: "abc", type: "tel", required: false });
    expect(isFieldValid(field)).toBe(false);
  });

  test("returns true for optional empty field", () => {
    const field = makeField({ value: "", type: "email", required: false });
    expect(isFieldValid(field)).toBe(true);
  });
});

describe("getErrorMessage", () => {
  test("returns Mandatory field for empty required field", () => {
    const field = makeField({ value: "", type: "text", required: true });
    expect(getErrorMessage(field)).toBe("Mandatory field");
  });

  test("returns Invalid email address for invalid email", () => {
    const field = makeField({ value: "bob", type: "email", required: true });
    expect(getErrorMessage(field)).toBe("Invalid email address");
  });

  test("returns Invalid phone number for invalid phone", () => {
    const field = makeField({ value: "abc", type: "tel", required: false });
    expect(getErrorMessage(field)).toBe("Invalid phone number");
  });

  test("returns empty string for valid field", () => {
    const field = makeField({
      value: "bob@example.com",
      type: "email",
      required: true,
    });
    expect(getErrorMessage(field)).toBe("");
  });
});