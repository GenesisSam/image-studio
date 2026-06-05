// @vitest-environment jsdom
import { describe, expect, it, vi, beforeAll } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ReferenceImageInput } from "@/components/reference-image-input";

beforeAll(() => {
  global.URL.createObjectURL = vi.fn(() => "blob:x");
});

function file(name: string) {
  return new File(["x"], name, { type: "image/png" });
}

describe("ReferenceImageInput", () => {
  it("accepts up to 3 images and blocks the 4th", () => {
    const onChange = vi.fn();
    render(
      <ReferenceImageInput
        value={[]}
        onChange={onChange}
        strength={0.65}
        onStrengthChange={() => {}}
      />,
    );
    const input = screen.getByTestId("ref-file-input") as HTMLInputElement;
    fireEvent.change(input, {
      target: {
        files: [file("a.png"), file("b.png"), file("c.png"), file("d.png")],
      },
    });
    expect(onChange.mock.calls.at(-1)![0].length).toBe(3);
  });

  it("shows strength slider only when images are present", () => {
    const { rerender } = render(
      <ReferenceImageInput
        value={[]}
        onChange={() => {}}
        strength={0.65}
        onStrengthChange={() => {}}
      />,
    );
    expect(screen.queryByRole("slider")).toBeNull();

    rerender(
      <ReferenceImageInput
        value={[file("a.png")]}
        onChange={() => {}}
        strength={0.65}
        onStrengthChange={() => {}}
      />,
    );
    expect(screen.getByRole("slider")).toBeTruthy();
  });

  it("removes an image when remove button is clicked", () => {
    const onChange = vi.fn();
    const files = [file("a.png"), file("b.png")];
    render(
      <ReferenceImageInput
        value={files}
        onChange={onChange}
        strength={0.65}
        onStrengthChange={() => {}}
      />,
    );
    const removeButtons = screen.getAllByRole("button", { name: "remove" });
    fireEvent.click(removeButtons[0]);
    expect(onChange.mock.calls.at(-1)![0]).toEqual([files[1]]);
  });
});
