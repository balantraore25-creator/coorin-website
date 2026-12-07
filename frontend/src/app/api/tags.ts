export const TAG_TYPES = [
  "Auth",
  "User",
  "Course",
  "Enrollment",
  "Module",
  "Lesson",
  "Quiz",
  "Question",
  "QuizAttempt",
  "Certificate",
  "Payment",
] as const

export type TagType = (typeof TAG_TYPES)[number]

type Entity = { id: string | number }

/** providesTags pour une liste : un tag LIST + un tag par élément */
export const providesList = <T extends Entity>(
  result: T[] | undefined,
  type: TagType
) => [
  { type, id: "LIST" as const },
  ...(result ?? []).map(({ id }) => ({ type, id })),
]

/** providesTags / invalidatesTags pour un seul élément */
export const providesOne = (type: TagType, id: string | number) => [
  { type, id },
]

/** invalidatesTags pour une liste */
export const invalidatesList = (type: TagType) => [
  { type, id: "LIST" as const },
]
